"""
User controller/router for user-related endpoints.
"""

from fastapi import APIRouter, status
from beanie import PydanticObjectId

from app.dependencies import UserServiceDep, HabitServiceDep, ProgressLogServiceDep
from app.schemas.responses import ApiResponse
from app.schemas.user_schemas import (
    UserCreateRequest,
    UserResponse,
    UserSummaryResponse
)
from app.exceptions import ResourceNotFoundException
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter(prefix="/user", tags=["User"])


@router.post(
    "/create",
    response_model=ApiResponse[UserResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
    description="Create a new user account with username and optional email"
)
async def create_user(
    request: UserCreateRequest,
    user_service: UserServiceDep
) -> ApiResponse[UserResponse]:
    """
    Create a new user.

    Args:
        request: User creation request data
        user_service: Injected UserService dependency

    Returns:
        ApiResponse containing the created user data
    """
    logger.info(f"Creating new user: {request.username}")

    user = await user_service.create(
        username=request.username,
        email=request.email
    )

    user_response = UserResponse(
        id=str(user.id),
        username=user.username,
        email=user.email,
        created_at=user.created_at
    )

    logger.info(f"User created successfully: {user.id}")

    return ApiResponse(
        success=True,
        message="User created successfully",
        data=user_response
    )


@router.get(
    "/{user_id}",
    response_model=ApiResponse[UserSummaryResponse],
    summary="Get user profile & summary",
    description="Retrieve user profile with habit and progress statistics"
)
async def get_user(
    user_id: str,
    user_service: UserServiceDep,
    habit_service: HabitServiceDep,
    progress_service: ProgressLogServiceDep
) -> ApiResponse[UserSummaryResponse]:
    """
    Get user profile with summary statistics.

    Args:
        user_id: User ID
        user_service: Injected UserService dependency
        habit_service: Injected HabitService dependency
        progress_service: Injected ProgressLogService dependency

    Returns:
        ApiResponse containing user data with statistics

    Raises:
        ResourceNotFoundException: If user is not found
    """
    logger.info(f"Fetching user profile: {user_id}")

    try:
        user_obj_id = PydanticObjectId(user_id)
    except Exception:
        raise ResourceNotFoundException("User", user_id)

    user = await user_service.get_by_id(user_obj_id)
    if not user:
        raise ResourceNotFoundException("User", user_id)

    # Get user statistics
    all_habits = await habit_service.get_by_user(user_obj_id)
    active_habits = [h for h in all_habits if h.is_active]

    # Count total logs for user
    total_logs = await progress_service.count(user_id=user_obj_id)

    user_summary = UserSummaryResponse(
        id=str(user.id),
        username=user.username,
        email=user.email,
        created_at=user.created_at,
        total_habits=len(all_habits),
        active_habits=len(active_habits),
        total_logs=total_logs
    )

    logger.info(f"User profile retrieved: {user_id}")

    return ApiResponse(
        success=True,
        message="User profile retrieved successfully",
        data=user_summary
    )
