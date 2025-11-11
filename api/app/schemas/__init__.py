"""
Schemas module for request/response models.
"""

from app.schemas.responses import (
    ApiResponse,
    ErrorResponse,
    ErrorDetail,
    PaginatedResponse,
    PaginationMeta,
)
from app.schemas.user_schemas import (
    UserCreateRequest,
    UserResponse,
    UserSummaryResponse,
)
from app.schemas.habit_schemas import (
    HabitCreateRequest,
    HabitUpdateRequest,
    HabitResponse,
    HabitDetailResponse,
)
from app.schemas.progress_schemas import (
    ProgressLogCreateRequest,
    ProgressLogResponse,
    HabitProgressResponse,
)
from app.schemas.stats_schemas import (
    RLStatsResponse,
    ActionPerformance,
)

__all__ = [
    # Response models
    "ApiResponse",
    "ErrorResponse",
    "ErrorDetail",
    "PaginatedResponse",
    "PaginationMeta",
    # User schemas
    "UserCreateRequest",
    "UserResponse",
    "UserSummaryResponse",
    # Habit schemas
    "HabitCreateRequest",
    "HabitUpdateRequest",
    "HabitResponse",
    "HabitDetailResponse",
    # Progress schemas
    "ProgressLogCreateRequest",
    "ProgressLogResponse",
    "HabitProgressResponse",
    # Stats schemas
    "RLStatsResponse",
    "ActionPerformance",
]
