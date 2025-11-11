"""
Progress controller/router for progress logging endpoints.
"""

from fastapi import APIRouter, status
from beanie import PydanticObjectId

from app.dependencies import ProgressLogServiceDep, HabitServiceDep
from app.schemas.responses import ApiResponse
from app.schemas.progress_schemas import (
    ProgressLogCreateRequest,
    ProgressLogResponse,
    HabitProgressResponse
)
from app.exceptions import ResourceNotFoundException
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter(prefix="/progress", tags=["Progress"])


@router.post(
    "/log",
    response_model=ApiResponse[ProgressLogResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Log daily progress",
    description="Log daily progress for a habit (completion or skip)"
)
async def log_progress(
    request: ProgressLogCreateRequest,
    progress_service: ProgressLogServiceDep
) -> ApiResponse[ProgressLogResponse]:
    """
    Log progress for a habit.

    Args:
        request: Progress log creation request data
        progress_service: Injected ProgressLogService dependency

    Returns:
        ApiResponse containing the created progress log
    """
    logger.info(
        f"Logging progress for habit: {request.habit_id}, "
        f"completed: {request.completed}"
    )

    try:
        user_obj_id = PydanticObjectId(request.user_id)
        habit_obj_id = PydanticObjectId(request.habit_id)
    except Exception as e:
        logger.error(f"Invalid ID format: {e}")
        raise ResourceNotFoundException("User or Habit", request.user_id)

    # Calculate streak based on previous logs
    current_streak = await progress_service.get_current_streak(
        user_id=user_obj_id,
        habit_id=habit_obj_id
    )
    if request.completed:
        current_streak += 1
    else:
        current_streak = 0

    progress_log = await progress_service.create(
        user_id=user_obj_id,
        habit_id=habit_obj_id,
        completed=request.completed,
        log_date=request.log_date,
        streak=current_streak,
        sentiment=request.sentiment,
        notes=request.notes
    )

    log_response = ProgressLogResponse(
        id=str(progress_log.id),
        user_id=str(progress_log.user.ref.id),  # type: ignore
        habit_id=str(progress_log.habit.ref.id),  # type: ignore
        log_date=progress_log.log_date,
        completed=progress_log.completed,
        streak=progress_log.streak,
        sentiment=progress_log.sentiment,
        notes=progress_log.notes,
        created_at=progress_log.created_at
    )

    logger.info(f"Progress logged successfully: {progress_log.id}")

    return ApiResponse(
        success=True,
        message="Progress logged successfully",
        data=log_response
    )


@router.get(
    "/{habit_id}",
    response_model=ApiResponse[HabitProgressResponse],
    summary="Get habit's progress logs & streak",
    description="Retrieve progress history and statistics for a specific habit"
)
async def get_habit_progress(
    habit_id: str,
    habit_service: HabitServiceDep,
    progress_service: ProgressLogServiceDep,
    limit: int = 30
) -> ApiResponse[HabitProgressResponse]:
    """
    Get progress logs and statistics for a habit.

    Args:
        habit_id: Habit ID
        limit: Maximum number of recent logs to return (default: 30)
        progress_service: Injected ProgressLogService dependency
        habit_service: Injected HabitService dependency

    Returns:
        ApiResponse containing habit progress summary

    Raises:
        ResourceNotFoundException: If habit is not found
    """
    logger.info(f"Fetching progress for habit: {habit_id}")

    try:
        habit_obj_id = PydanticObjectId(habit_id)
    except Exception:
        raise ResourceNotFoundException("Habit", habit_id)

    # Get habit details
    habit = await habit_service.get_by_id(habit_obj_id)
    if not habit:
        raise ResourceNotFoundException("Habit", habit_id)

    # Get all progress logs
    all_logs = await progress_service.get_by_habit(habit_obj_id)

    # Get recent logs (limited)
    recent_logs = await progress_service.get_by_habit(habit_obj_id, limit=limit)

    # Calculate statistics
    user_id = PydanticObjectId(habit.user.ref.id)  # type: ignore
    current_streak = await progress_service.get_current_streak(
        user_id=user_id,
        habit_id=habit_obj_id
    )

    # Calculate longest streak from logs
    longest_streak = 0
    temp_streak = 0
    for log in sorted(all_logs, key=lambda x: x.log_date):
        if log.completed:
            temp_streak += 1
            longest_streak = max(longest_streak, temp_streak)
        else:
            temp_streak = 0

    total_logs = len(all_logs)
    completed_count = len([log for log in all_logs if log.completed])
    completion_rate = (completed_count / total_logs * 100) if total_logs > 0 else 0.0

    # Convert logs to response format
    log_responses = [
        ProgressLogResponse(
            id=str(log.id),
            user_id=str(log.user.ref.id),  # type: ignore
            habit_id=str(log.habit.ref.id),  # type: ignore
            log_date=log.log_date,
            completed=log.completed,
            streak=log.streak,
            sentiment=log.sentiment,
            notes=log.notes,
            created_at=log.created_at
        )
        for log in recent_logs
    ]

    progress_summary = HabitProgressResponse(
        habit_id=str(habit.id),
        habit_name=habit.name,
        current_streak=current_streak,
        longest_streak=longest_streak,
        total_logs=total_logs,
        completed_count=completed_count,
        completion_rate=round(completion_rate, 2),
        recent_logs=log_responses
    )

    logger.info(f"Progress retrieved for habit: {habit_id}")

    return ApiResponse(
        success=True,
        message="Habit progress retrieved successfully",
        data=progress_summary
    )
