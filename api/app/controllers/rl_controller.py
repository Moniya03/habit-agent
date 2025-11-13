"""
RL controller for statistics and feedback endpoints.

Endpoints:
- GET /rl/stats/{habit_id}: Get RL statistics for a habit
- POST /rl/feedback: Manually provide feedback for an interaction
- GET /rl/interactions/{habit_id}: Get interaction history
"""

from fastapi import APIRouter, status, HTTPException, Query
from beanie import PydanticObjectId
from typing import List

from app.schemas.rl_schemas import (
    RLStatsResponse,
    FeedbackRequest,
    FeedbackResponse
)
from app.schemas.responses import ApiResponse
from app.services.reward_service import get_reward_service
from app.services.rl_agent import get_rl_agent
from app.models import User, Habit, Interaction
from app.dependencies import CurrentUser
from app.utils.logger import setup_logger
from app.exceptions import ResourceNotFoundException

logger = setup_logger(__name__)

router = APIRouter(prefix="/rl", tags=["RL"])


@router.get(
    "/stats/{habit_id}",
    response_model=ApiResponse[RLStatsResponse],
    status_code=status.HTTP_200_OK,
    summary="Get RL statistics for a habit"
)
async def get_stats(
    habit_id: str,
    current_user: CurrentUser
) -> ApiResponse[RLStatsResponse]:
    """
    Get RL statistics and performance metrics for a specific habit.

    Args:
        habit_id: Habit ID
        current_user: Authenticated user

    Returns:
        RL statistics including total interactions, average reward, best action, etc.
    """
    try:
        user_obj_id = PydanticObjectId(current_user.id)
        habit_obj_id = PydanticObjectId(habit_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid habit_id format"
        )

    # Verify habit exists and belongs to user
    habit = await Habit.get(habit_obj_id)
    if not habit:
        raise ResourceNotFoundException("Habit", habit_id)

    if habit.user.ref.id != user_obj_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Habit does not belong to user"
        )

    logger.info(f"Fetching RL stats for habit {habit_id}, user {current_user.id}")

    # Get stats from database
    reward_service = get_reward_service()
    rl_stat = await reward_service.get_stats_for_habit(user_obj_id, habit_obj_id)

    if not rl_stat:
        # Return default stats if none exist yet
        return ApiResponse(
            success=True,
            message="No statistics available yet",
            data=RLStatsResponse(
                habit_id=habit_id,
                total_interactions=0,
                average_reward=0.0,
                best_action=None,
                action_stats={},
                updated_at=habit.created_at
            )
        )

    # Get live stats from RL agent for UCB scores
    agent = get_rl_agent()

    # Create a sample context to get current UCB scores
    # In production, you might want to pass the actual last context
    from app.types.rl_context import RLContext
    sample_context = RLContext(
        habit_name=habit.name,
        sentiment="neutral",
        intent="check_in",
        time_of_day="unknown",
        streak=0
    )

    live_stats = agent.get_stats_summary(sample_context)

    # Merge database stats with live UCB scores
    action_stats = {}
    for action, db_data in rl_stat.action_stats.items():
        live_data = live_stats.get(action, {})
        action_stats[action] = {
            "mean_reward": db_data.get("mean_reward", 0.0),
            "count": db_data.get("count", 0),
            "ucb_score": live_data.get("ucb_score", 0.0)
        }

    return ApiResponse(
        success=True,
        message="Statistics retrieved successfully",
        data=RLStatsResponse(
            habit_id=habit_id,
            total_interactions=rl_stat.total_interactions,
            average_reward=rl_stat.average_reward,
            best_action=rl_stat.best_action,
            action_stats=action_stats,
            updated_at=rl_stat.updated_at
        )
    )


@router.post(
    "/feedback",
    response_model=ApiResponse[FeedbackResponse],
    status_code=status.HTTP_200_OK,
    summary="Provide manual feedback for an interaction"
)
async def provide_feedback(
    request: FeedbackRequest,
    current_user: CurrentUser
) -> ApiResponse[FeedbackResponse]:
    """
    Manually provide or update feedback for an interaction.

    Useful for:
    - Manual corrections
    - Testing
    - Providing feedback outside the normal flow

    Args:
        request: FeedbackRequest with interaction_id and reward
        current_user: Authenticated user

    Returns:
        Confirmation of feedback application
    """
    logger.info(f"Manual feedback: interaction={request.interaction_id}, reward={request.reward}")

    # Verify interaction exists and belongs to user
    try:
        interaction_obj_id = PydanticObjectId(request.interaction_id)
        interaction = await Interaction.get(interaction_obj_id)

        if not interaction:
            raise ResourceNotFoundException("Interaction", request.interaction_id)

        user_obj_id = PydanticObjectId(current_user.id)
        if interaction.user.ref.id != user_obj_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Interaction does not belong to user"
            )

    except Exception as e:
        logger.error(f"Error verifying interaction: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid interaction_id"
        )

    # Apply feedback
    reward_service = get_reward_service()
    success = await reward_service.manual_feedback(
        interaction_id=request.interaction_id,
        reward=request.reward
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to apply feedback"
        )

    return ApiResponse(
        success=True,
        message="Feedback applied successfully",
        data=FeedbackResponse(
            success=True,
            message="RL model updated with your feedback",
            interaction_id=request.interaction_id,
            reward=request.reward
        )
    )


@router.get(
    "/interactions/{habit_id}",
    response_model=ApiResponse[List[dict]],
    status_code=status.HTTP_200_OK,
    summary="Get interaction history for a habit"
)
async def get_interactions(
    habit_id: str,
    current_user: CurrentUser,
    limit: int = Query(50, ge=1, le=200)
) -> ApiResponse[List[dict]]:
    """
    Get the interaction history for a specific habit.

    Args:
        habit_id: Habit ID
        current_user: Authenticated user
        limit: Maximum number of interactions to return

    Returns:
        List of interactions with context, action, reward, and timestamp
    """
    try:
        user_obj_id = PydanticObjectId(current_user.id)
        habit_obj_id = PydanticObjectId(habit_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid habit_id format"
        )

    # Verify habit exists and belongs to user
    habit = await Habit.get(habit_obj_id)
    if not habit:
        raise ResourceNotFoundException("Habit", habit_id)

    if habit.user.ref.id != user_obj_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Habit does not belong to user"
        )

    logger.info(f"Fetching interactions for habit {habit_id}, user {current_user.id}")

    # Get interactions
    reward_service = get_reward_service()
    interactions = await reward_service.get_all_interactions_for_habit(
        user_obj_id,
        habit_obj_id,
        limit=limit
    )

    # Format response
    interaction_list = []
    for interaction in interactions:
        interaction_list.append({
            "id": str(interaction.id),
            "context": interaction.context.model_dump(),
            "action": interaction.action,
            "reward": interaction.reward,
            "timestamp": interaction.timestamp.isoformat()
        })

    return ApiResponse(
        success=True,
        message=f"Retrieved {len(interaction_list)} interactions",
        data=interaction_list
    )
