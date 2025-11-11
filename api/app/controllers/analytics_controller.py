"""
Analytics controller/router for RL stats and analytics endpoints.
"""

from typing import Dict, Any
from fastapi import APIRouter, status
from beanie import PydanticObjectId

from app.dependencies import RLStatsServiceDep, HabitServiceDep
from app.schemas.responses import ApiResponse
from app.schemas.stats_schemas import RLStatsResponse
from app.exceptions import ResourceNotFoundException
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter(prefix="/stats", tags=["Analytics"])


@router.get(
    "/{habit_id}",
    response_model=ApiResponse[RLStatsResponse],
    summary="Get RL stats, action performance, avg reward",
    description="Retrieve reinforcement learning statistics and action performance metrics for a habit"
)
async def get_rl_stats(
    habit_id: str,
    rl_stats_service: RLStatsServiceDep,
    habit_service: HabitServiceDep
) -> ApiResponse[RLStatsResponse]:
    """
    Get RL statistics for a habit.

    Args:
        habit_id: Habit ID
        rl_stats_service: Injected RLStatsService dependency
        habit_service: Injected HabitService dependency

    Returns:
        ApiResponse containing RL statistics and performance metrics

    Raises:
        ResourceNotFoundException: If habit or stats are not found
    """
    logger.info(f"Fetching RL stats for habit: {habit_id}")

    try:
        habit_obj_id = PydanticObjectId(habit_id)
    except Exception:
        raise ResourceNotFoundException("Habit", habit_id)

    # Verify habit exists
    habit = await habit_service.get_by_id(habit_obj_id)
    if not habit:
        raise ResourceNotFoundException("Habit", habit_id)

    # Get RL stats for the habit
    rl_stats = await rl_stats_service.get_by_habit(habit_obj_id)

    # If no stats exist yet, create a default response
    if not rl_stats:
        logger.info(f"No RL stats found for habit: {habit_id}, returning defaults")
        stats_response = RLStatsResponse(
            id="",
            user_id=str(habit.user.ref.id),  # type: ignore
            habit_id=str(habit.id),
            habit_name=habit.name,
            total_interactions=0,
            average_reward=0.0,
            best_action=None,
            action_performance={},
            updated_at=habit.created_at
        )
    else:
        # Use the first stats record (most recent)
        stats = rl_stats[0]

        # For now, create a placeholder for action_performance
        # This can be enhanced later when interaction data is available
        action_performance: Dict[str, Any] = {}
        if stats.best_action:
            action_performance[stats.best_action] = {
                "count": stats.total_interactions,
                "avg_reward": stats.average_reward
            }

        stats_response = RLStatsResponse(
            id=str(stats.id),
            user_id=str(stats.user.ref.id),  # type: ignore
            habit_id=str(stats.habit.ref.id),  # type: ignore
            habit_name=habit.name,
            total_interactions=stats.total_interactions,
            average_reward=round(stats.average_reward, 4),
            best_action=stats.best_action,
            action_performance=action_performance,
            updated_at=stats.updated_at
        )

    logger.info(f"RL stats retrieved for habit: {habit_id}")

    return ApiResponse(
        success=True,
        message="RL statistics retrieved successfully",
        data=stats_response
    )
