"""
Habit controller/router for habit-related endpoints.
Clean separation of concerns - controllers handle HTTP, services handle business logic.
"""

from fastapi import APIRouter, status
from beanie import PydanticObjectId

from app.dependencies import HabitServiceDep, ProgressLogServiceDep, CurrentUser
from app.middleware.auth import VerifiedHabit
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
            user_id=habit_service._get_user_id_from_link(habit.user),
            name=habit.name,
            goal=habit.goal,
            time_preference=habit.time_preference,
            category=habit.category,
            is_active=habit.is_active,
            current_streak=habit.current_streak,
            best_streak=habit.best_streak,
            total_completions=habit.total_completions,
            last_completed_at=habit.last_completed_at,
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
                user_id=habit_service._get_user_id_from_link(habit.user),
                name=habit.name,
                goal=habit.goal,
                time_preference=habit.time_preference,
                category=habit.category,
                is_active=habit.is_active,
                current_streak=habit.current_streak,
                best_streak=habit.best_streak,
                total_completions=habit.total_completions,
                last_completed_at=habit.last_completed_at,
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
    verified_habit: VerifiedHabit,
    current_user: CurrentUser,
    habit_service: HabitServiceDep,
    progress_service: ProgressLogServiceDep
) -> ApiResponse[HabitDetailResponse]:
    """Get detailed habit information including statistics."""
    # Middleware already verified ownership
    habit = verified_habit
    habit_obj_id = PydanticObjectId(str(habit.id))
    user_obj_id = PydanticObjectId(current_user.id)

    # Get statistics from services
    completion_rate = await progress_service.calculate_completion_rate(user_obj_id, habit_obj_id, days=30)
    total_logs = await progress_service.count(habit_id=habit_obj_id)

    return ApiResponse(
        success=True,
        message="Habit details retrieved successfully",
        data=HabitDetailResponse(
            id=str(habit.id),
            user_id=habit_service._get_user_id_from_link(habit.user),
            name=habit.name,
            goal=habit.goal,
            time_preference=habit.time_preference,
            category=habit.category,
            is_active=habit.is_active,
            current_streak=habit.current_streak,
            best_streak=habit.best_streak,
            total_completions=habit.total_completions,
            last_completed_at=habit.last_completed_at,
            created_at=habit.created_at,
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
    request: HabitUpdateRequest,
    verified_habit: VerifiedHabit,
    habit_service: HabitServiceDep
) -> ApiResponse[HabitResponse]:
    """Update habit information for the authenticated user."""
    # Middleware already verified ownership
    habit = verified_habit
    habit_obj_id = PydanticObjectId(str(habit.id))

    # Update via service
    update_data = request.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(habit, key) and key not in ['id', 'created_at', 'user']:
            setattr(habit, key, value)

    await habit.save()
    logger.info(f"Updated habit: {habit_obj_id}")

    return ApiResponse(
        success=True,
        message="Habit updated successfully",
        data=HabitResponse(
            id=str(habit.id),
            user_id=habit_service._get_user_id_from_link(habit.user),
            name=habit.name,
            goal=habit.goal,
            time_preference=habit.time_preference,
            category=habit.category,
            is_active=habit.is_active,
            current_streak=habit.current_streak,
            best_streak=habit.best_streak,
            total_completions=habit.total_completions,
            last_completed_at=habit.last_completed_at,
            created_at=habit.created_at
        )
    )


@router.delete(
    "/{habit_id}",
    response_model=ApiResponse[None],
    summary="Delete a habit"
)
async def delete_habit(
    verified_habit: VerifiedHabit
) -> ApiResponse[None]:
    """Delete a habit for the authenticated user."""
    # Middleware already verified ownership
    await verified_habit.delete()
    logger.info(f"Habit deleted successfully: {verified_habit.id}")

    return ApiResponse(
        success=True,
        message="Habit deleted successfully",
        data=None
    )
