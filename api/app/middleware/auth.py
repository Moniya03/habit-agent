"""
Authentication and authorization middleware.
Provides dependency injection for resource ownership verification.
"""

from typing import Annotated
from fastapi import Depends, Path
from beanie import PydanticObjectId

from app.dependencies import CurrentUser, HabitServiceDep, ProgressLogServiceDep
from app.exceptions import ResourceNotFoundException
from app.models.habits import Habit
from app.models.progress_logs import ProgressLog


async def verify_habit_ownership(
    habit_id: Annotated[str, Path()],
    current_user: CurrentUser,
    habit_service: HabitServiceDep
) -> Habit:
    """
    Middleware dependency to verify habit ownership.

    Args:
        habit_id: Habit ID from path parameter
        current_user: Authenticated user from dependency
        habit_service: Habit service from dependency

    Returns:
        Habit object if found and owned by user

    Raises:
        ResourceNotFoundException: If habit not found or not owned by user
    """
    try:
        habit_obj_id = PydanticObjectId(habit_id)
        user_obj_id = PydanticObjectId(current_user.id)
    except Exception:
        raise ResourceNotFoundException("Habit", habit_id)

    habit = await habit_service.get_by_id_and_user(habit_obj_id, user_obj_id)
    if not habit:
        raise ResourceNotFoundException("Habit", habit_id)

    return habit


async def verify_progress_log_ownership(
    log_id: Annotated[str, Path()],
    current_user: CurrentUser,
    progress_service: ProgressLogServiceDep
) -> ProgressLog:
    """
    Middleware dependency to verify progress log ownership.

    Args:
        log_id: Progress log ID from path parameter
        current_user: Authenticated user from dependency
        progress_service: Progress log service from dependency

    Returns:
        ProgressLog object if found and owned by user

    Raises:
        ResourceNotFoundException: If log not found or not owned by user
    """
    try:
        log_obj_id = PydanticObjectId(log_id)
        user_obj_id = PydanticObjectId(current_user.id)
    except Exception:
        raise ResourceNotFoundException("ProgressLog", log_id)

    log = await progress_service.get_by_id_and_user(log_obj_id, user_obj_id)
    if not log:
        raise ResourceNotFoundException("ProgressLog", log_id)

    return log


# Type aliases for cleaner controller signatures
VerifiedHabit = Annotated[Habit, Depends(verify_habit_ownership)]
VerifiedProgressLog = Annotated[ProgressLog, Depends(verify_progress_log_ownership)]
