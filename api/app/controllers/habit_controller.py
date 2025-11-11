"""
Habit controller/router for habit-related endpoints.
"""

from fastapi import APIRouter, status
from beanie import PydanticObjectId

from app.dependencies import HabitServiceDep, ProgressLogServiceDep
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

router = APIRouter(prefix="/habit", tags=["Habit"])


@router.post(
    "/create",
    response_model=ApiResponse[HabitResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new habit",
    description="Create a new habit for a user with goal and time preferences"
)
async def create_habit(
    request: HabitCreateRequest,
    habit_service: HabitServiceDep
) -> ApiResponse[HabitResponse]:
    """
    Create a new habit.

    Args:
        request: Habit creation request data
        habit_service: Injected HabitService dependency

    Returns:
        ApiResponse containing the created habit data
    """
    logger.info(f"Creating new habit: {request.name} for user: {request.user_id}")

    try:
        user_obj_id = PydanticObjectId(request.user_id)
    except Exception:
        raise ResourceNotFoundException("User", request.user_id)

    habit = await habit_service.create(
        user_id=user_obj_id,
        name=request.name,
        goal=request.goal,
        time_preference=request.time_preference,
        category=request.category
    )

    habit_response = HabitResponse(
        id=str(habit.id),
        user_id=str(habit.user.ref.id),  # type: ignore
        name=habit.name,
        goal=habit.goal,
        time_preference=habit.time_preference,
        category=habit.category,
        is_active=habit.is_active,
        created_at=habit.created_at
    )

    logger.info(f"Habit created successfully: {habit.id}")

    return ApiResponse(
        success=True,
        message="Habit created successfully",
        data=habit_response
    )


@router.get(
    "/list/{user_id}",
    response_model=ApiResponse[list[HabitResponse]],
    summary="Get all habits for a user",
    description="Retrieve all habits (active and inactive) for a specific user"
)
async def list_user_habits(
    user_id: str,
    habit_service: HabitServiceDep
) -> ApiResponse[list[HabitResponse]]:
    """
    Get all habits for a user.

    Args:
        user_id: User ID
        habit_service: Injected HabitService dependency

    Returns:
        ApiResponse containing list of user's habits
    """
    logger.info(f"Fetching habits for user: {user_id}")

    try:
        user_obj_id = PydanticObjectId(user_id)
    except Exception:
        raise ResourceNotFoundException("User", user_id)

    habits = await habit_service.get_by_user(user_obj_id)

    habit_responses = [
        HabitResponse(
            id=str(habit.id),
            user_id=str(habit.user.ref.id),  # type: ignore
            name=habit.name,
            goal=habit.goal,
            time_preference=habit.time_preference,
            category=habit.category,
            is_active=habit.is_active,
            created_at=habit.created_at
        )
        for habit in habits
    ]

    logger.info(f"Retrieved {len(habit_responses)} habits for user: {user_id}")

    return ApiResponse(
        success=True,
        message=f"Retrieved {len(habit_responses)} habits",
        data=habit_responses
    )


@router.get(
    "/{habit_id}",
    response_model=ApiResponse[HabitDetailResponse],
    summary="Get habit details",
    description="Retrieve detailed information about a specific habit including statistics"
)
async def get_habit(
    habit_id: str,
    habit_service: HabitServiceDep,
    progress_service: ProgressLogServiceDep
) -> ApiResponse[HabitDetailResponse]:
    """
    Get detailed habit information.

    Args:
        habit_id: Habit ID
        habit_service: Injected HabitService dependency
        progress_service: Injected ProgressLogService dependency

    Returns:
        ApiResponse containing detailed habit data with statistics

    Raises:
        ResourceNotFoundException: If habit is not found
    """
    logger.info(f"Fetching habit details: {habit_id}")

    try:
        habit_obj_id = PydanticObjectId(habit_id)
    except Exception:
        raise ResourceNotFoundException("Habit", habit_id)

    habit = await habit_service.get_by_id(habit_obj_id)
    if not habit:
        raise ResourceNotFoundException("Habit", habit_id)

    # Get habit statistics
    current_streak = await progress_service.get_current_streak(
        user_id=PydanticObjectId(habit.user.ref.id),  # type: ignore
        habit_id=habit_obj_id
    )
    all_logs = await progress_service.get_by_habit(habit_obj_id)
    total_logs = len(all_logs)
    completed_logs = len([log for log in all_logs if log.completed])
    completion_rate = (completed_logs / total_logs * 100) if total_logs > 0 else 0.0

    habit_detail = HabitDetailResponse(
        id=str(habit.id),
        user_id=str(habit.user.ref.id),  # type: ignore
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

    logger.info(f"Habit details retrieved: {habit_id}")

    return ApiResponse(
        success=True,
        message="Habit details retrieved successfully",
        data=habit_detail
    )


@router.put(
    "/{habit_id}",
    response_model=ApiResponse[HabitResponse],
    summary="Update a habit",
    description="Update habit details such as goal, time preference, or active status"
)
async def update_habit(
    habit_id: str,
    request: HabitUpdateRequest,
    habit_service: HabitServiceDep
) -> ApiResponse[HabitResponse]:
    """
    Update habit information.

    Args:
        habit_id: Habit ID
        request: Habit update request data
        habit_service: Injected HabitService dependency

    Returns:
        ApiResponse containing updated habit data

    Raises:
        ResourceNotFoundException: If habit is not found
    """
    logger.info(f"Updating habit: {habit_id}")

    try:
        habit_obj_id = PydanticObjectId(habit_id)
    except Exception:
        raise ResourceNotFoundException("Habit", habit_id)

    # Build update data (only include non-None values)
    update_data = request.model_dump(exclude_none=True)

    habit = await habit_service.update(habit_obj_id, **update_data)
    if not habit:
        raise ResourceNotFoundException("Habit", habit_id)

    habit_response = HabitResponse(
        id=str(habit.id),
        user_id=str(habit.user.ref.id),  # type: ignore
        name=habit.name,
        goal=habit.goal,
        time_preference=habit.time_preference,
        category=habit.category,
        is_active=habit.is_active,
        created_at=habit.created_at
    )

    logger.info(f"Habit updated successfully: {habit_id}")

    return ApiResponse(
        success=True,
        message="Habit updated successfully",
        data=habit_response
    )


@router.delete(
    "/{habit_id}",
    response_model=ApiResponse[None],
    summary="Delete/deactivate a habit",
    description="Soft delete a habit by marking it as inactive"
)
async def delete_habit(
    habit_id: str,
    habit_service: HabitServiceDep
) -> ApiResponse[None]:
    """
    Delete (deactivate) a habit.

    Args:
        habit_id: Habit ID
        habit_service: Injected HabitService dependency

    Returns:
        ApiResponse confirming deletion

    Raises:
        ResourceNotFoundException: If habit is not found
    """
    logger.info(f"Deleting habit: {habit_id}")

    try:
        habit_obj_id = PydanticObjectId(habit_id)
    except Exception:
        raise ResourceNotFoundException("Habit", habit_id)

    success = await habit_service.delete(habit_obj_id)
    if not success:
        raise ResourceNotFoundException("Habit", habit_id)

    logger.info(f"Habit deleted successfully: {habit_id}")

    return ApiResponse(
        success=True,
        message="Habit deleted successfully",
        data=None
    )
