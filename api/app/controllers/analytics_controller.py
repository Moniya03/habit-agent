"""
Analytics controller/router for RL stats and analytics endpoints.
Clean separation of concerns - controllers handle HTTP, services handle business logic.
"""

from typing import Dict, Any
from fastapi import APIRouter, status
from beanie import PydanticObjectId

from app.dependencies import RLStatsServiceDep, HabitServiceDep, CurrentUser
from app.schemas.responses import ApiResponse
from app.schemas.stats_schemas import RLStatsResponse
from app.exceptions import ResourceNotFoundException
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter(prefix="/stats", tags=["Analytics"])


def _get_id_from_link(link) -> str:
    """Helper to extract ID from Beanie Link."""
    if hasattr(link, 'ref'):
        return str(link.ref.id)  # type: ignore
    return str(link.id)  # type: ignore


async def _verify_habit_ownership(habit, user_id: str, habit_id: str):
    """Helper to verify habit belongs to user."""
    if not habit:
        raise ResourceNotFoundException("Habit", habit_id)

    habit_user_id = _get_id_from_link(habit.user)
    if habit_user_id != user_id:
        raise ResourceNotFoundException("Habit", habit_id)


@router.get(
    "/{habit_id}",
    response_model=ApiResponse[RLStatsResponse],
    summary="Get RL stats for habit"
)
async def get_rl_stats(
    habit_id: str,
    current_user: CurrentUser,
    habit_service: HabitServiceDep,
    rl_stats_service: RLStatsServiceDep
) -> ApiResponse[RLStatsResponse]:
    """Get reinforcement learning statistics and action performance metrics for a habit."""
    try:
        habit_obj_id = PydanticObjectId(habit_id)
    except Exception:
        raise ResourceNotFoundException("Habit", habit_id)

    # Verify habit ownership
    habit = await habit_service.get_by_id(habit_obj_id)
    if not habit:
        raise ResourceNotFoundException("Habit", habit_id)

    habit_user_id = _get_id_from_link(habit.user)
    if habit_user_id != str(current_user.id):
        raise ResourceNotFoundException("Habit", habit_id)

    # Get RL stats
    rl_stats = await rl_stats_service.get_by_habit(habit_obj_id)

    # If no stats exist yet, return defaults
    if not rl_stats:
        return ApiResponse(
            success=True,
            message="No RL statistics found for this habit",
            data=RLStatsResponse(
                id="",
                user_id=str(current_user.id) if current_user.id else "",
                habit_id=str(habit.id),
                habit_name=habit.name,
                total_interactions=0,
                average_reward=0.0,
                best_action=None,
                action_performance={},
                updated_at=habit.created_at
            )
        )

    # Use the most recent stats
    stats = rl_stats[0]

    # Build action performance data
    action_performance: Dict[str, Any] = {}
    if stats.best_action:
        action_performance[stats.best_action] = {
            "count": stats.total_interactions,
            "avg_reward": stats.average_reward
        }

    return ApiResponse(
        success=True,
        message="RL statistics retrieved successfully",
        data=RLStatsResponse(
            id=str(stats.id),
            user_id=_get_id_from_link(stats.user),
            habit_id=_get_id_from_link(stats.habit),
            habit_name=habit.name,
            total_interactions=stats.total_interactions,
            average_reward=round(stats.average_reward, 4),
            best_action=stats.best_action,
            action_performance=action_performance,
            updated_at=stats.updated_at
        )
    )
