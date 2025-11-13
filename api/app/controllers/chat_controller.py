"""
Chat controller for LangGraph parsing and RL recommendations.

Endpoints:
- POST /chat: Parse user message into RLContext
- POST /recommend: Get RL action recommendation and execute it
"""

from fastapi import APIRouter, status, HTTPException
from beanie import PydanticObjectId
from datetime import datetime

from app.schemas.chat_schemas import (
    ChatRequest,
    ChatResponse,
    RecommendRequest,
    RecommendResponse
)
from app.schemas.responses import ApiResponse
from app.services.langraph_service import get_langraph_service
from app.services.rl_agent import get_rl_agent
from app.services.action_handler import get_action_handler
from app.models import User, Habit, Interaction
from app.utils.logger import setup_logger
from app.exceptions import ResourceNotFoundException

logger = setup_logger(__name__)

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post(
    "",
    response_model=ApiResponse[ChatResponse],
    status_code=status.HTTP_200_OK,
    summary="Parse user message into structured context"
)
async def chat(request: ChatRequest) -> ApiResponse[ChatResponse]:
    """
    Parse a user's chat message using LangGraph pipeline.

    Extracts:
    - sentiment
    - intent
    - time_of_day
    - streak (from DB)

    Args:
        request: ChatRequest with message, user_id, habit_id

    Returns:
        Parsed RLContext
    """
    try:
        user_obj_id = PydanticObjectId(request.user_id)
        habit_obj_id = PydanticObjectId(request.habit_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user_id or habit_id format"
        )

    # Verify user and habit exist
    user = await User.get(user_obj_id)
    if not user:
        raise ResourceNotFoundException("User", request.user_id)

    habit = await Habit.get(habit_obj_id)
    if not habit:
        raise ResourceNotFoundException("Habit", request.habit_id)

    # Verify habit belongs to user
    if habit.user.ref.id != user_obj_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Habit does not belong to user"
        )

    logger.info(f"Processing chat for user {request.user_id}, habit '{habit.name}': {request.message}")

    # Run LangGraph pipeline
    try:
        langraph_service = get_langraph_service()
        rl_context = await langraph_service.run_langraph(
            message=request.message,
            user_id=request.user_id,
            habit_id=request.habit_id,
            habit_name=habit.name
        )

        logger.info(f"Successfully parsed context: {rl_context.model_dump()}")

        return ApiResponse(
            success=True,
            message="Message parsed successfully",
            data=ChatResponse(parsed_context=rl_context)
        )

    except ValueError as e:
        # This is a controlled error from LangGraph (e.g., API key issues, parsing failures)
        error_msg = str(e)
        logger.error(f"Error parsing message: {error_msg}")

        # Check if it's an API key related error
        if "OPENAI_API_KEY" in error_msg or "api" in error_msg.lower() and "key" in error_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="AI service not configured. Please set your OPENAI_API_KEY in the backend configuration."
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to parse message: {error_msg}"
            )
    except Exception as e:
        logger.error(f"Error parsing message: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse message: {str(e)}"
        )


@router.post(
    "/recommend",
    response_model=ApiResponse[RecommendResponse],
    status_code=status.HTTP_200_OK,
    summary="Get RL action recommendation"
)
async def recommend(request: RecommendRequest) -> ApiResponse[RecommendResponse]:
    """
    Get an action recommendation from the RL agent and execute it.

    Workflow:
    1. RL agent selects best action using UCB1
    2. Action handler generates appropriate response
    3. Store Interaction with reward=0 (to be updated later)

    Args:
        request: RecommendRequest with user_id, habit_id, context

    Returns:
        RecommendResponse with action and generated message
    """
    try:
        user_obj_id = PydanticObjectId(request.user_id)
        habit_obj_id = PydanticObjectId(request.habit_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user_id or habit_id format"
        )

    # Verify user and habit exist
    user = await User.get(user_obj_id)
    if not user:
        raise ResourceNotFoundException("User", request.user_id)

    habit = await Habit.get(habit_obj_id)
    if not habit:
        raise ResourceNotFoundException("Habit", request.habit_id)

    # Verify habit belongs to user
    if habit.user.ref.id != user_obj_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Habit does not belong to user"
        )

    logger.info(f"Getting recommendation for user {request.user_id}, habit '{habit.name}'")

    try:
        # Get RL agent and select action
        agent = get_rl_agent()
        selected_action = agent.select_action(request.context)

        logger.info(f"RL agent selected action: {selected_action}")

        # Execute action and generate message
        action_handler = get_action_handler()
        message = await action_handler.execute_action(
            action=selected_action,
            context=request.context,
            habit=habit
        )

        logger.info(f"Generated message: {message}")

        # Store Interaction with reward=0 (placeholder)
        from beanie import Link
        interaction = Interaction(
            user=Link(user, User),  # type: ignore
            habit=Link(habit, Habit),  # type: ignore
            context=request.context,
            action=selected_action,  # type: ignore
            reward=0.0,
            timestamp=datetime.utcnow()
        )
        await interaction.insert()

        logger.info(f"Stored interaction {interaction.id} with reward=0")

        return ApiResponse(
            success=True,
            message="Recommendation generated successfully",
            data=RecommendResponse(
                action=selected_action,
                message=message,
                interaction_id=str(interaction.id)
            )
        )

    except Exception as e:
        logger.error(f"Error generating recommendation: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate recommendation: {str(e)}"
        )
