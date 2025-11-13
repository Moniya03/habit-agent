"""
User controller/router for user-related endpoints.
Clean separation of concerns - controllers handle HTTP, services handle business logic.
"""

from fastapi import APIRouter, status, Query
from beanie import PydanticObjectId

from app.dependencies import UserServiceDep, HabitServiceDep, ProgressLogServiceDep
from app.schemas.responses import ApiResponse
from app.schemas.user_schemas import (
    UserCreateRequest,
    UserResponse,
    UserSummaryResponse,
    UserUpdateRequest
)
from app.exceptions import ResourceNotFoundException
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "",
    response_model=ApiResponse[UserResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create new user"
)
async def create_user(
    request: UserCreateRequest,
    user_service: UserServiceDep
) -> ApiResponse[UserResponse]:
    """Create a new user account."""
    logger.info(f"Creating new user: {request.username}")

    user = await user_service.create(
        username=request.username,
        email=request.email,
        password_hash=""  # Password hash should be handled by auth service
    )

    return ApiResponse(
        success=True,
        message="User created successfully",
        data=UserResponse(
            id=str(user.id),
            username=user.username,
            email=user.email,
            created_at=user.created_at
        )
    )


@router.get(
    "",
    response_model=ApiResponse[list[UserResponse]],
    summary="Get all users"
)
async def list_users(
    user_service: UserServiceDep,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100)
) -> ApiResponse[list[UserResponse]]:
    """Get all users with pagination."""
    users = await user_service.get_all(skip=skip, limit=limit)

    return ApiResponse(
        success=True,
        message=f"Retrieved {len(users)} users",
        data=[
            UserResponse(
                id=str(user.id),
                username=user.username,
                email=user.email,
                created_at=user.created_at
            )
            for user in users
        ]
    )


@router.get(
    "/{user_id}",
    response_model=ApiResponse[UserSummaryResponse],
    summary="Get user by ID"
)
async def get_user(
    user_id: str,
    user_service: UserServiceDep,
    habit_service: HabitServiceDep,
    progress_service: ProgressLogServiceDep
) -> ApiResponse[UserSummaryResponse]:
    """Get user profile with summary statistics."""
    try:
        user_obj_id = PydanticObjectId(user_id)
    except Exception:
        raise ResourceNotFoundException("User", user_id)

    user = await user_service.get_by_id(user_obj_id)
    if not user:
        raise ResourceNotFoundException("User", user_id)

    # Get statistics from services
    all_habits = await habit_service.get_by_user(user_obj_id)
    active_habits = [h for h in all_habits if h.is_active]
    total_logs = await progress_service.count(user_id=user_obj_id)

    return ApiResponse(
        success=True,
        message="User profile retrieved successfully",
        data=UserSummaryResponse(
            id=str(user.id),
            username=user.username,
            email=user.email,
            created_at=user.created_at,
            total_habits=len(all_habits),
            active_habits=len(active_habits),
            total_logs=total_logs
        )
    )


@router.put(
    "/{user_id}",
    response_model=ApiResponse[UserResponse],
    summary="Update user"
)
async def update_user(
    user_id: str,
    request: UserUpdateRequest,
    user_service: UserServiceDep
) -> ApiResponse[UserResponse]:
    """Update user information."""
    try:
        user_obj_id = PydanticObjectId(user_id)
    except Exception:
        raise ResourceNotFoundException("User", user_id)

    # Build update dictionary from request
    update_data = request.model_dump(exclude_unset=True)

    user = await user_service.update(user_obj_id, update_data)
    if not user:
        raise ResourceNotFoundException("User", user_id)

    return ApiResponse(
        success=True,
        message="User updated successfully",
        data=UserResponse(
            id=str(user.id),
            username=user.username,
            email=user.email,
            created_at=user.created_at
        )
    )


@router.delete(
    "/{user_id}",
    response_model=ApiResponse[None],
    summary="Delete user"
)
async def delete_user(
    user_id: str,
    user_service: UserServiceDep
) -> ApiResponse[None]:
    """Delete a user account."""
    try:
        user_obj_id = PydanticObjectId(user_id)
    except Exception:
        raise ResourceNotFoundException("User", user_id)

    deleted = await user_service.delete(user_obj_id)
    if not deleted:
        raise ResourceNotFoundException("User", user_id)

    return ApiResponse(
        success=True,
        message="User deleted successfully",
        data=None
    )
