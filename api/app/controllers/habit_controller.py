"""
Habit controller/router for habit-related endpoints.
Clean separation of concerns - controllers handle HTTP, services handle business logic.
"""

from fastapi import APIRouter, status
from beanie import PydanticObjectId

from app.dependencies import HabitServiceDep, ProgressLogServiceDep, CurrentUser
from app.schemas.responses import ApiResponse
from app.schemas.habit_schemas import (
    HabitCreateRequest,
    HabitUpdateRequest,
    HabitResponse,
    HabitDetailResponse
)
from app.exceptions import ResourceNotFoundException
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter(prefix="/habits", tags=["Habits"])


def _get_user_id_from_link(link) -> str:
    """Helper to extract user ID from Beanie Link."""
    if hasattr(link, 'ref'):
        return str(link.ref.id)  # type: ignore
    return str(link.id)  # type: ignore


async def _verify_habit_ownership(habit, user_id: str, habit_id: str):
    """Helper to verify habit belongs to user."""
    if not habit:
        raise ResourceNotFoundException("Habit", habit_id)
    
    habit_user_id = _get_user_id_from_link(habit.user)
    if habit_user_id != user_id:
        raise ResourceNotFoundException("Habit", habit_id)


@router.post(
    "",
    response_model=ApiResponse[HabitResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new habit"
)
async def create_habit(
    request: HabitCreateRequest,
    current_user: CurrentUser,
    habit_service: HabitServiceDep
) -> ApiResponse[HabitResponse]:
    """Create a new habit for the authenticated user."""
    user_obj_id = PydanticObjectId(current_user.id)

    habit = await habit_service.create(
        user_id=user_obj_id,
        name=request.name,
        goal=request.goal,
        time_preference=request.time_preference,
        category=request.category
    )

    return ApiResponse(
        success=True,
        message="Habit created successfully",
        data=HabitResponse(
            id=str(habit.id),
            user_id=_get_user_id_from_link(habit.user),
            name=habit.name,
            goal=habit.goal,
            time_preference=habit.time_preference,
            category=habit.category,
            is_active=habit.is_active,
            created_at=habit.created_at
        )
    )


@router.get(
    "",
    response_model=ApiResponse[list[HabitResponse]],
    summary="Get all habits for authenticated user"
)
async def list_user_habits(
    current_user: CurrentUser,
    habit_service: HabitServiceDep
) -> ApiResponse[list[HabitResponse]]:
    """Get all habits (active and inactive) for the authenticated user."""
    user_obj_id = PydanticObjectId(current_user.id)
    habits = await habit_service.get_by_user(user_obj_id)

    return ApiResponse(
        success=True,
        message=f"Retrieved {len(habits)} habits",
        data=[
            HabitResponse(
                id=str(habit.id),
                user_id=_get_user_id_from_link(habit.user),
                name=habit.name,
                goal=habit.goal,
                time_preference=habit.time_preference,
                category=habit.category,
                is_active=habit.is_active,
                created_at=habit.created_at
            )
            for habit in habits
        ]
    )


@router.get(
    "/{habit_id}",
    response_model=ApiResponse[HabitDetailResponse],
    summary="Get habit details with statistics"
)
async def get_habit(
    habit_id: str,
    current_user: CurrentUser,
    habit_service: HabitServiceDep,
    progress_service: ProgressLogServiceDep
) -> ApiResponse[HabitDetailResponse]:
    """Get detailed habit information including statistics."""
    try:
        habit_obj_id = PydanticObjectId(habit_id)
    except Exception:
        raise ResourceNotFoundException("Habit", habit_id)

    habit = await habit_service.get_by_id(habit_obj_id)
    await _verify_habit_ownership(habit, current_user.id, habit_id)

    # Get statistics from services
    user_obj_id = PydanticObjectId(current_user.id)
    current_streak = await progress_service.get_current_streak(user_obj_id, habit_obj_id)
    completion_rate = await progress_service.calculate_completion_rate(user_obj_id, habit_obj_id, days=30)
    total_logs = await progress_service.count(habit_id=habit_obj_id)

    return ApiResponse(
        success=True,
        message="Habit details retrieved successfully",
        data=HabitDetailResponse(
            id=str(habit.id),
            user_id=_get_user_id_from_link(habit.user),
            name=habit.name,
            goal=habit.goal,
            time_preference=habit.time_preference,
            category=habit.category,
            is_active=habit.is_active,
            created_at=habit.created_at,
            current_streak=current_streak,
            total_logs=total_logs,
            completion_rate=round(completion_rate, 2)
        )
    )


@router.put(
    "/{habit_id}",
    response_model=ApiResponse[HabitResponse],
    summary="Update a habit"
)
async def update_habit(
    habit_id: str,
    request: HabitUpdateRequest,
    current_user: CurrentUser,
    habit_service: HabitServiceDep
) -> ApiResponse[HabitResponse]:
    """Update habit information for the authenticated user."""
    try:
        habit_obj_id = PydanticObjectId(habit_id)
    except Exception:
        raise ResourceNotFoundException("Habit", habit_id)

    # Verify ownership
    habit = await habit_service.get_by_id(habit_obj_id)
    await _verify_habit_ownership(habit, current_user.id, habit_id)

    # Update with dict from request
    update_data = request.model_dump(exclude_unset=True)
    habit = await habit_service.update(habit_obj_id, update_data)
    
    if not habit:
        raise ResourceNotFoundException("Habit", habit_id)

    return ApiResponse(
        success=True,
        message="Habit updated successfully",
        data=HabitResponse(
            id=str(habit.id),
            user_id=_get_user_id_from_link(habit.user),
            name=habit.name,
            goal=habit.goal,
            time_preference=habit.time_preference,
            category=habit.category,
            is_active=habit.is_active,
            created_at=habit.created_at
        )
    )


@router.delete(
    "/{habit_id}",
    response_model=ApiResponse[None],
    summary="Delete a habit"
)
async def delete_habit(
    habit_id: str,
    current_user: CurrentUser,
    habit_service: HabitServiceDep
) -> ApiResponse[None]:
    """Delete a habit for the authenticated user."""
    try:
        habit_obj_id = PydanticObjectId(habit_id)
    except Exception:
        raise ResourceNotFoundException("Habit", habit_id)

    # Verify ownership before deletion
    habit = await habit_service.get_by_id(habit_obj_id)
    await _verify_habit_ownership(habit, current_user.id, habit_id)

    # Delete the habit
    await habit.delete()
    logger.info(f"Habit deleted successfully: {habit_id}")

    return ApiResponse(
        success=True,
        message="Habit deleted successfully",
        data=None
    )
