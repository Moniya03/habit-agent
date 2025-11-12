"""
Authentication controller for handling user authentication endpoints.
"""

from fastapi import APIRouter, Response, status
from app.dependencies import AuthServiceDep, CurrentUser
from app.schemas.auth_schemas import (
    SignupRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
    RefreshTokenRequest
)
from app.schemas.responses import ApiResponse
from app.utils.logger import setup_logger
from app.config import settings

logger = setup_logger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", response_model=ApiResponse[UserResponse], status_code=status.HTTP_201_CREATED)
async def signup(
    request: SignupRequest,
    auth_service: AuthServiceDep
) -> ApiResponse[UserResponse]:
    """
    Register a new user.

    - **username**: Unique username (3-50 characters)
    - **email**: Valid email address
    - **password**: Password (minimum 8 characters)
    """
    logger.info(f"Signup request for username: {request.username}")

    user = await auth_service.signup(
        username=request.username,
        email=request.email,
        password=request.password
    )

    user_response = UserResponse(
        id=str(user.id),
        username=user.username,
        email=user.email,
        is_active=user.is_active,
        created_at=user.created_at
    )

    logger.info(f"User {user.username} registered successfully")
    return ApiResponse(
        success=True,
        message="User registered successfully",
        data=user_response
    )


@router.post("/login", response_model=ApiResponse[UserResponse])
async def login(
    request: LoginRequest,
    response: Response,
    auth_service: AuthServiceDep
) -> ApiResponse[UserResponse]:
    """
    Login with username and password.

    Returns user data and sets HTTP-only cookies for tokens.

    - **username**: Username
    - **password**: Password
    """
    logger.info(f"Login request for username: {request.username}")

    user, access_token, refresh_token = await auth_service.login(
        username=request.username,
        password=request.password
    )

    # Set HTTP-only secure cookies
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=True,  # Set to True in production with HTTPS
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/"
    )

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,  # Set to True in production with HTTPS
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path="/"
    )

    user_response = UserResponse(
        id=str(user.id),
        username=user.username,
        email=user.email,
        is_active=user.is_active,
        created_at=user.created_at
    )

    logger.info(f"User {user.username} logged in successfully")
    return ApiResponse(
        success=True,
        message="Login successful",
        data=user_response
    )


@router.post("/logout")
async def logout(
    response: Response,
    current_user: CurrentUser,
    auth_service: AuthServiceDep
) -> ApiResponse[None]:
    """
    Logout the current user.

    Invalidates refresh token and clears cookies.
    """
    logger.info(f"Logout request for user: {current_user.username}")

    await auth_service.logout(current_user)

    # Clear cookies
    response.delete_cookie(key="access_token", path="/")
    response.delete_cookie(key="refresh_token", path="/")

    logger.info(f"User {current_user.username} logged out successfully")
    return ApiResponse(
        success=True,
        message="Logout successful",
        data=None
    )


@router.post("/refresh", response_model=ApiResponse[None])
async def refresh_token(
    request: RefreshTokenRequest,
    response: Response,
    auth_service: AuthServiceDep
) -> ApiResponse[None]:
    """
    Refresh the access token using a refresh token.

    - **refresh_token**: Valid refresh token
    """
    logger.info("Refresh token request")

    access_token = await auth_service.refresh_access_token(request.refresh_token)

    # Set new access token cookie
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=True,  # Set to True in production with HTTPS
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/"
    )

    logger.info("Access token refreshed successfully")
    return ApiResponse(
        success=True,
        message="Token refreshed successfully",
        data=None
    )


@router.get("/me", response_model=ApiResponse[UserResponse])
async def get_current_user_info(
    current_user: CurrentUser
) -> ApiResponse[UserResponse]:
    """
    Get current authenticated user information.

    Requires valid access token in cookie.
    """
    user_response = UserResponse(
        id=str(current_user.id),
        username=current_user.username,
        email=current_user.email,
        is_active=current_user.is_active,
        created_at=current_user.created_at
    )

    return ApiResponse(
        success=True,
        message="User data retrieved successfully",
        data=user_response
    )
