"""
Dependency injection utilities for FastAPI endpoints.
"""

from typing import Annotated
from fastapi import Depends

from app.services.user_service import UserService
from app.services.habit_service import HabitService
from app.services.progress_log_service import ProgressLogService
from app.services.rl_stats_service import RLStatsService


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


# Type aliases for cleaner controller signatures
UserServiceDep = Annotated[UserService, Depends(get_user_service)]
HabitServiceDep = Annotated[HabitService, Depends(get_habit_service)]
ProgressLogServiceDep = Annotated[ProgressLogService, Depends(get_progress_log_service)]
RLStatsServiceDep = Annotated[RLStatsService, Depends(get_rl_stats_service)]
