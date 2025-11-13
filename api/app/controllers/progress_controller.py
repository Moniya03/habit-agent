"""
Progress controller/router for progress logging endpoints.
Clean separation of concerns - controllers handle HTTP, services handle business logic.
"""

from fastapi import APIRouter, status, Query
from beanie import PydanticObjectId

from app.dependencies import ProgressLogServiceDep, HabitServiceDep, CurrentUser
from app.schemas.responses import ApiResponse
from app.schemas.progress_schemas import (
    ProgressLogCreateRequest,
    ProgressLogResponse,
    ProgressLogUpdateRequest,
    HabitProgressResponse
)
from app.exceptions import ResourceNotFoundException
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter(prefix="/progress", tags=["Progress"])


def _get_id_from_link(link) -> str:
    """Helper to extract ID from Beanie Link."""
    if hasattr(link, 'ref'):
        return str(link.ref.id)  # type: ignore
    return str(link.id)  # type: ignore


async def _verify_habit_ownership(habit, user_id: str, habit_id: str):
    """Helper to verify habit belongs to user."""
    if not habit:
        raise ResourceNotFoundException("Habit", habit_id)
    
    habit_user_id = _get_id_from_link(habit.user)
    if habit_user_id != user_id:
        raise ResourceNotFoundException("Habit", habit_id)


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
    try:
        habit_obj_id = PydanticObjectId(request.habit_id)
    except Exception:
        raise ResourceNotFoundException("Habit", request.habit_id)

    # Verify habit exists and belongs to current user
    habit = await habit_service.get_by_id(habit_obj_id)
    await _verify_habit_ownership(habit, current_user.id, request.habit_id)

    user_obj_id = PydanticObjectId(current_user.id)

    # Calculate streak
    current_streak = await progress_service.get_current_streak(user_obj_id, habit_obj_id)
    new_streak = current_streak + 1 if request.completed else 0

    progress_log = await progress_service.create(
        user_id=user_obj_id,
        habit_id=habit_obj_id,
        completed=request.completed,
        log_date=request.log_date,
        streak=new_streak,
        sentiment=request.sentiment,
        notes=request.notes
    )

    return ApiResponse(
        success=True,
        message="Progress logged successfully",
        data=ProgressLogResponse(
            id=str(progress_log.id),
            user_id=_get_id_from_link(progress_log.user),
            habit_id=_get_id_from_link(progress_log.habit),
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
                user_id=_get_id_from_link(log.user),
                habit_id=_get_id_from_link(log.habit),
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
    habit_id: str,
    current_user: CurrentUser,
    habit_service: HabitServiceDep,
    progress_service: ProgressLogServiceDep,
    limit: int = Query(30, ge=1, le=100)
) -> ApiResponse[HabitProgressResponse]:
    """Get progress history and statistics for a specific habit."""
    try:
        habit_obj_id = PydanticObjectId(habit_id)
    except Exception:
        raise ResourceNotFoundException("Habit", habit_id)

    # Verify habit ownership
    habit = await habit_service.get_by_id(habit_obj_id)
    await _verify_habit_ownership(habit, current_user.id, habit_id)

    user_obj_id = PydanticObjectId(current_user.id)

    # Get statistics from service
    current_streak = await progress_service.get_current_streak(user_obj_id, habit_obj_id)
    total_logs = await progress_service.count(habit_id=habit_obj_id)
    recent_logs = await progress_service.get_by_habit(habit_obj_id, limit=limit)
    
    # Calculate completion rate
    completed_count = await progress_service.count(habit_id=habit_obj_id, completed=True)
    completion_rate = (completed_count / total_logs * 100) if total_logs > 0 else 0.0

    # Calculate longest streak from recent logs
    all_logs_for_streak = await progress_service.get_by_habit(habit_obj_id, limit=1000)
    longest_streak = 0
    temp_streak = 0
    for log in sorted(all_logs_for_streak, key=lambda x: x.log_date):
        if log.completed:
            temp_streak += 1
            longest_streak = max(longest_streak, temp_streak)
        else:
            temp_streak = 0

    return ApiResponse(
        success=True,
        message="Habit progress retrieved successfully",
        data=HabitProgressResponse(
            habit_id=str(habit.id),
            habit_name=habit.name,
            current_streak=current_streak,
            longest_streak=longest_streak,
            total_logs=total_logs,
            completed_count=completed_count,
            completion_rate=round(completion_rate, 2),
            recent_logs=[
                ProgressLogResponse(
                    id=str(log.id),
                    user_id=_get_id_from_link(log.user),
                    habit_id=_get_id_from_link(log.habit),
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
    log_id: str,
    current_user: CurrentUser,
    progress_service: ProgressLogServiceDep
) -> ApiResponse[ProgressLogResponse]:
    """Get a specific progress log by ID."""
    try:
        log_obj_id = PydanticObjectId(log_id)
    except Exception:
        raise ResourceNotFoundException("ProgressLog", log_id)

    log = await progress_service.get_by_id(log_obj_id)
    if not log:
        raise ResourceNotFoundException("ProgressLog", log_id)

    # Verify ownership
    log_user_id = _get_id_from_link(log.user)
    if log_user_id != current_user.id:
        raise ResourceNotFoundException("ProgressLog", log_id)

    return ApiResponse(
        success=True,
        message="Progress log retrieved successfully",
        data=ProgressLogResponse(
            id=str(log.id),
            user_id=_get_id_from_link(log.user),
            habit_id=_get_id_from_link(log.habit),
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
    log_id: str,
    request: ProgressLogUpdateRequest,
    current_user: CurrentUser,
    progress_service: ProgressLogServiceDep
) -> ApiResponse[ProgressLogResponse]:
    """Update a progress log."""
    try:
        log_obj_id = PydanticObjectId(log_id)
    except Exception:
        raise ResourceNotFoundException("ProgressLog", log_id)

    log = await progress_service.get_by_id(log_obj_id)
    if not log:
        raise ResourceNotFoundException("ProgressLog", log_id)

    # Verify ownership
    log_user_id = _get_id_from_link(log.user)
    if log_user_id != current_user.id:
        raise ResourceNotFoundException("ProgressLog", log_id)

    # Update
    update_data = request.model_dump(exclude_unset=True)
    log = await progress_service.update(log_obj_id, update_data)
    
    if not log:
        raise ResourceNotFoundException("ProgressLog", log_id)

    return ApiResponse(
        success=True,
        message="Progress log updated successfully",
        data=ProgressLogResponse(
            id=str(log.id),
            user_id=_get_id_from_link(log.user),
            habit_id=_get_id_from_link(log.habit),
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
    log_id: str,
    current_user: CurrentUser,
    progress_service: ProgressLogServiceDep
) -> ApiResponse[None]:
    """Delete a progress log."""
    try:
        log_obj_id = PydanticObjectId(log_id)
    except Exception:
        raise ResourceNotFoundException("ProgressLog", log_id)

    log = await progress_service.get_by_id(log_obj_id)
    if not log:
        raise ResourceNotFoundException("ProgressLog", log_id)

    # Verify ownership
    log_user_id = _get_id_from_link(log.user)
    if log_user_id != current_user.id:
        raise ResourceNotFoundException("ProgressLog", log_id)

    # Delete
    await log.delete()

    return ApiResponse(
        success=True,
        message="Progress log deleted successfully",
        data=None
    )
