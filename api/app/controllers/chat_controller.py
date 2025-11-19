"""
Chat controller for LangGraph parsing and RL recommendations.

Endpoints:
- POST /chat: Parse user message into RLContext (DEPRECATED - use /recommend)
- POST /recommend: Get RL action recommendation and execute it (uses new LangGraph)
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
from app.langraph.graph.workflow import get_habit_rl_graph
from app.models import User, Habit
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
    summary="Get RL action recommendation using LangGraph"
)
async def recommend(request: RecommendRequest) -> ApiResponse[RecommendResponse]:
    """
    Get an action recommendation from the RL agent and execute it.

    NEW: Uses the clean LangGraph workflow for end-to-end processing.

    Workflow:
    1. Parse user message → RLContext
    2. Fetch habit data and streak
    3. RL agent selects action using UCB1
    4. Execute action → generate message
    5. Store interaction with reward=0 (updated when progress logged)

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
        # Use the new LangGraph workflow
        graph = get_habit_rl_graph()

        # Create a simple message from context if not provided
        # In a real scenario, you might extract this from the request
        message = f"Status update for {habit.name}"

        # Run the graph workflow
        result = await graph.run(
            user_id=request.user_id,
            habit_id=request.habit_id,
            message=message
        )

        # Check for errors
        error = result.get("error")
        if error:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=error
            )

        # Extract results
        action = result.get("selected_action") or "stay_silent"
        response_message = result.get("generated_message") or "Keep going!"
        interaction_id = result.get("interaction_id")

        logger.info(
            f"LangGraph completed: action={action}, interaction={interaction_id}"
        )

        return ApiResponse(
            success=True,
            message="Recommendation generated successfully",
            data=RecommendResponse(
                action=action,  # type: ignore
                message=response_message,
                interaction_id=interaction_id
            )
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating recommendation: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate recommendation: {str(e)}"
        )
