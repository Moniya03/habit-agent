"""
Progress controller/router for progress logging endpoints.
Clean separation of concerns - controllers handle HTTP, services handle business logic.
"""

from fastapi import APIRouter, status, Query, HTTPException
from beanie import PydanticObjectId

from app.dependencies import ProgressLogServiceDep, HabitServiceDep, CurrentUser
from app.middleware.auth import VerifiedHabit, VerifiedProgressLog
from app.schemas.responses import ApiResponse
from app.schemas.progress_schemas import (
    ProgressLogCreateRequest,
    ProgressLogResponse,
    ProgressLogUpdateRequest,
    HabitProgressResponse
)
from app.exceptions import ResourceNotFoundException
from app.utils.logger import setup_logger
from app.services.reward_service import RewardService

logger = setup_logger(__name__)

router = APIRouter(prefix="/progress", tags=["Progress"])


@router.post(
    "",
    response_model=ApiResponse[ProgressLogResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Log daily progress"
)
async def log_progress(
    request: ProgressLogCreateRequest,
    current_user: CurrentUser,
    habit_service: HabitServiceDep,
    progress_service: ProgressLogServiceDep
) -> ApiResponse[ProgressLogResponse]:
    """Log progress for a habit."""
    logger.info(f"Received progress log request: {request.model_dump()}")

    try:
        habit_obj_id = PydanticObjectId(request.habit_id)
        user_obj_id = PydanticObjectId(current_user.id)
    except Exception as e:
        logger.error(f"Invalid ID format: {e}")
        raise ResourceNotFoundException("Habit", request.habit_id)

    # Service handles ownership verification
    habit = await habit_service.get_by_id_and_user(habit_obj_id, user_obj_id)
    if not habit:
        logger.warning(f"Habit {request.habit_id} not found for user {current_user.id}")
        raise ResourceNotFoundException("Habit", request.habit_id)

    # Calculate streak properly based on consecutive days
    from datetime import date, timedelta

    log_date = request.log_date or date.today()

    # Get recent completed logs to calculate streak
    recent_logs = await progress_service.get_by_user_and_habit(
        user_obj_id, habit_obj_id, limit=100
    )

    # Calculate current streak
    new_streak = 0
    if request.completed:
        new_streak = 1
        check_date = log_date - timedelta(days=1)

        # Check for consecutive days before this log
        for log in sorted(recent_logs, key=lambda x: x.log_date, reverse=True):
            if log.completed and log.log_date == check_date:
                new_streak += 1
                check_date -= timedelta(days=1)
            elif log.log_date < check_date:
                break

    logger.info(
        f"Creating progress log: user={user_obj_id}, habit={habit_obj_id}, "
        f"completed={request.completed}, streak={new_streak}, log_date={log_date}"
    )

    try:
        progress_log = await progress_service.create(
            user_id=user_obj_id,
            habit_id=habit_obj_id,
            completed=request.completed,
            log_date=log_date,
            streak=new_streak,
            sentiment=request.sentiment,
            notes=request.notes
        )
        logger.info(f"Progress log created successfully with ID: {progress_log.id}")

        # Update habit statistics
        if request.completed:
            habit.current_streak = new_streak
            habit.total_completions = (habit.total_completions or 0) + 1
            habit.last_completed_at = progress_log.created_at
            if new_streak > (habit.best_streak or 0):
                habit.best_streak = new_streak
        else:
            habit.current_streak = 0

        await habit.save()
        logger.info(f"Updated habit {habit_obj_id} with streak stats: current={habit.current_streak}, best={habit.best_streak}, total={habit.total_completions}")

    except Exception as e:
        logger.error(f"Error creating progress log: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create progress log: {str(e)}"
        )

    # ✅ NEW: Compute and apply delayed reward for RL agent
    try:
        logger.info(
            f"Attempting to apply reward: user_id={user_obj_id}, habit_id={habit_obj_id}, "
            f"completed={request.completed}, habit_name={habit.name}"
        )

        interaction_id = await RewardService.compute_and_apply_reward(
            user_id=user_obj_id,
            habit_id=habit_obj_id,
            completed=request.completed,
            habit_name=habit.name
        )

        if interaction_id:
            logger.info(f"Applied reward to interaction {interaction_id}")
        else:
            logger.warning("No recent interaction found to reward")

    except Exception as e:
        # Don't fail progress logging if reward computation fails
        logger.error(f"Error computing reward: {e}", exc_info=True)

    return ApiResponse(
        success=True,
        message="Progress logged successfully",
        data=ProgressLogResponse(
            id=str(progress_log.id),
            user_id=progress_service._get_id_from_link(progress_log.user),
            habit_id=progress_service._get_id_from_link(progress_log.habit),
            log_date=progress_log.log_date,
            completed=progress_log.completed,
            streak=progress_log.streak,
            sentiment=progress_log.sentiment,
            notes=progress_log.notes,
            created_at=progress_log.created_at
        )
    )



@router.get(
    "",
    response_model=ApiResponse[list[ProgressLogResponse]],
    summary="Get all progress logs for user"
)
async def list_user_progress(
    current_user: CurrentUser,
    progress_service: ProgressLogServiceDep,
    skip: int = Query(0, ge=0),
    limit: int = Query(30, ge=1, le=100)
) -> ApiResponse[list[ProgressLogResponse]]:
    """Get all progress logs for the authenticated user."""
    user_obj_id = PydanticObjectId(current_user.id)
    logs = await progress_service.get_by_user(user_obj_id, skip=skip, limit=limit)

    return ApiResponse(
        success=True,
        message=f"Retrieved {len(logs)} progress logs",
        data=[
            ProgressLogResponse(
                id=str(log.id),
                user_id=progress_service._get_id_from_link(log.user),
                habit_id=progress_service._get_id_from_link(log.habit),
                log_date=log.log_date,
                completed=log.completed,
                streak=log.streak,
                sentiment=log.sentiment,
                notes=log.notes,
                created_at=log.created_at
            )
            for log in logs
        ]
    )


@router.get(
    "/habit/{habit_id}",
    response_model=ApiResponse[HabitProgressResponse],
    summary="Get habit's progress logs & statistics"
)
async def get_habit_progress(
    verified_habit: VerifiedHabit,
    current_user: CurrentUser,
    progress_service: ProgressLogServiceDep,
    limit: int = Query(30, ge=1, le=100)
) -> ApiResponse[HabitProgressResponse]:
    """Get progress history and statistics for a specific habit."""
    # Middleware already verified ownership
    habit = verified_habit
    habit_obj_id = PydanticObjectId(str(habit.id))

    # Get recent logs
    recent_logs = await progress_service.get_by_habit(habit_obj_id, limit=limit)

    # Get total log counts from ProgressLog table
    total_logs = await progress_service.count(habit_id=habit_obj_id)
    completed_count = await progress_service.count(habit_id=habit_obj_id, completed=True)

    # If no ProgressLogs exist but Habit has completions, use Habit's data
    # This handles the case where habits were created before ProgressLog tracking
    if total_logs == 0 and habit.total_completions and habit.total_completions > 0:
        total_logs = habit.total_completions
        completed_count = habit.total_completions
        completion_rate = 100.0  # All tracked completions are successful
    else:
        completion_rate = (completed_count / total_logs * 100) if total_logs > 0 else 0.0

    # Use habit's stored streak data
    return ApiResponse(
        success=True,
        message="Habit progress retrieved successfully",
        data=HabitProgressResponse(
            habit_id=str(habit.id),
            habit_name=habit.name,
            current_streak=habit.current_streak,
            longest_streak=habit.best_streak,
            total_logs=total_logs,
            completed_count=completed_count,
            completion_rate=round(completion_rate, 2),
            recent_logs=[
                ProgressLogResponse(
                    id=str(log.id),
                    user_id=progress_service._get_id_from_link(log.user),
                    habit_id=progress_service._get_id_from_link(log.habit),
                    log_date=log.log_date,
                    completed=log.completed,
                    streak=log.streak,
                    sentiment=log.sentiment,
                    notes=log.notes,
                    created_at=log.created_at
                )
                for log in recent_logs
            ]
        )
    )


@router.get(
    "/{log_id}",
    response_model=ApiResponse[ProgressLogResponse],
    summary="Get progress log by ID"
)
async def get_progress_log(
    verified_log: VerifiedProgressLog,
    progress_service: ProgressLogServiceDep
) -> ApiResponse[ProgressLogResponse]:
    """Get a specific progress log by ID."""
    # Middleware already verified ownership
    log = verified_log

    return ApiResponse(
        success=True,
        message="Progress log retrieved successfully",
        data=ProgressLogResponse(
            id=str(log.id),
            user_id=progress_service._get_id_from_link(log.user),
            habit_id=progress_service._get_id_from_link(log.habit),
            log_date=log.log_date,
            completed=log.completed,
            streak=log.streak,
            sentiment=log.sentiment,
            notes=log.notes,
            created_at=log.created_at
        )
    )


@router.put(
    "/{log_id}",
    response_model=ApiResponse[ProgressLogResponse],
    summary="Update progress log"
)
async def update_progress_log(
    request: ProgressLogUpdateRequest,
    verified_log: VerifiedProgressLog,
    progress_service: ProgressLogServiceDep
) -> ApiResponse[ProgressLogResponse]:
    """Update a progress log."""
    # Middleware already verified ownership
    log = verified_log

    # Update
    update_data = request.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(log, key) and key not in ['id', 'created_at', 'user', 'habit']:
            setattr(log, key, value)

    await log.save()
    logger.info(f"Updated progress log: {log.id}")

    return ApiResponse(
        success=True,
        message="Progress log updated successfully",
        data=ProgressLogResponse(
            id=str(log.id),
            user_id=progress_service._get_id_from_link(log.user),
            habit_id=progress_service._get_id_from_link(log.habit),
            log_date=log.log_date,
            completed=log.completed,
            streak=log.streak,
            sentiment=log.sentiment,
            notes=log.notes,
            created_at=log.created_at
        )
    )


@router.delete(
    "/{log_id}",
    response_model=ApiResponse[None],
    summary="Delete progress log"
)
async def delete_progress_log(
    verified_log: VerifiedProgressLog
) -> ApiResponse[None]:
    """Delete a progress log."""
    # Middleware already verified ownership
    await verified_log.delete()
    logger.info(f"Progress log deleted successfully: {verified_log.id}")

    return ApiResponse(
        success=True,
        message="Progress log deleted successfully",
        data=None
    )
