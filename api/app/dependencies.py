"""
Dependency injection utilities for FastAPI endpoints.
"""

from typing import Annotated, Optional
from fastapi import Depends, Cookie

from app.services.user_service import UserService
from app.services.habit_service import HabitService
from app.services.progress_log_service import ProgressLogService
from app.services.rl_stats_service import RLStatsService
from app.services.auth_service import AuthService
from app.models.users import User
from app.exceptions import UnauthorizedException


# Service dependencies using FastAPI's Depends
def get_user_service() -> UserService:
    """Dependency for UserService."""
    return UserService()


def get_habit_service() -> HabitService:
    """Dependency for HabitService."""
    return HabitService()


def get_progress_log_service() -> ProgressLogService:
    """Dependency for ProgressLogService."""
    return ProgressLogService()


def get_rl_stats_service() -> RLStatsService:
    """Dependency for RLStatsService."""
    return RLStatsService()


def get_auth_service() -> AuthService:
    """Dependency for AuthService."""
    return AuthService()


async def get_current_user(
    access_token: Optional[str] = Cookie(None),
    auth_service: AuthService = Depends(get_auth_service)
) -> User:
    """Get the current authenticated user from the access token cookie."""
    if not access_token:
        raise UnauthorizedException("Not authenticated")

    user = await auth_service.get_current_user(access_token)
    return user


# Type aliases for cleaner controller signatures
UserServiceDep = Annotated[UserService, Depends(get_user_service)]
HabitServiceDep = Annotated[HabitService, Depends(get_habit_service)]
ProgressLogServiceDep = Annotated[ProgressLogService, Depends(get_progress_log_service)]
RLStatsServiceDep = Annotated[RLStatsService, Depends(get_rl_stats_service)]
AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
CurrentUser = Annotated[User, Depends(get_current_user)]
