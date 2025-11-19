"""
Graph nodes for the Habit RL Agent workflow.

Each node is a self-contained function that processes the state
and returns an updated state.
"""

import json
from typing import Dict, Any

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import SecretStr

from app.langraph.state import RLAgentState
from app.langraph.tools import fetch_habit_data, fetch_user_streak, store_interaction
from app.types.rl_context import RLContext
from app.services.rl_agent import get_rl_agent
from app.services.action_handler import get_action_handler
from app.models import Habit
from app.utils.logger import setup_logger
from app.config import settings

logger = setup_logger(__name__)


# Initialize LLM
llm = ChatOpenAI(
    model="gpt-5-mini",
    api_key=SecretStr(settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None,
    temperature=0.1
)


async def parse_context_node(state: RLAgentState) -> RLAgentState:
    """
    Node 1: Parse user message into structured RLContext.

    Extracts:
    - sentiment
    - intent
    - time_of_day
    """
    logger.info(f"[NODE 1] Parsing message: '{state.get('message', '')}'")

    try:
        message = state.get("message", "")

        if not message:
            return {
                **state,
                "error": "No message provided"
            }

        system_prompt = """You are a JSON-only API that analyzes user emotions and intentions in habit tracking.

Analyze the user's message and return ONLY a valid JSON object with exactly these three fields:
- sentiment: Must be one of [positive, negative, neutral, frustrated, motivated]
- intent: Must be one of [check_in, seek_help, report_progress, ask_question, celebrate]
- time_of_day: Must be one of [morning, afternoon, evening, night, unknown]

Examples:
Input: "I'm struggling to wake up early for my gym routine"
Output: {"sentiment": "frustrated", "intent": "seek_help", "time_of_day": "morning"}

Input: "Just finished my workout! Feeling great!"
Output: {"sentiment": "positive", "intent": "celebrate", "time_of_day": "unknown"}

Return ONLY the JSON object, no other text."""

        user_prompt = f"Message: {message}"

        # Call LLM
        response = await llm.ainvoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])

        # Parse JSON response
        content = str(response.content).strip()
        if content.startswith("```json"):
            content = content.replace("```json", "").replace("```", "").strip()

        parsed_data = json.loads(content)

        logger.info(f"[NODE 1] Parsed context: {parsed_data}")

        # Store parsed data temporarily, will create full RLContext after fetching habit data
        return {
            **state,
            "metadata": {
                **state.get("metadata", {}),
                "parsed_data": parsed_data,
                "parsing_success": True
            }
        }

    except Exception as e:
        logger.error(f"[NODE 1] Error parsing message: {e}", exc_info=True)
        return {
            **state,
            "error": f"Failed to parse message: {str(e)}"
        }


async def fetch_data_node(state: RLAgentState) -> RLAgentState:
    """
    Node 2: Fetch habit data and current streak from database.
    Creates complete RLContext with habit_name.
    """
    logger.info("[NODE 2] Fetching habit data and streak")

    try:
        user_id = state.get("user_id")
        habit_id = state.get("habit_id")
        metadata = state.get("metadata", {})
        parsed_data = metadata.get("parsed_data", {})

        if not user_id or not habit_id:
            return {
                **state,
                "error": "Missing user_id or habit_id"
            }

        # Fetch habit data
        habit_data = await fetch_habit_data(habit_id)
        if not habit_data:
            return {
                **state,
                "error": f"Habit not found: {habit_id}"
            }

        # Fetch current streak
        streak = await fetch_user_streak(user_id, habit_id)

        # Create complete RLContext with habit_name
        context = RLContext(
            habit_name=habit_data["name"],
            sentiment=parsed_data.get("sentiment", "neutral"),
            intent=parsed_data.get("intent", "check_in"),
            time_of_day=parsed_data.get("time_of_day", "unknown"),
            streak=streak
        )

        logger.info(
            f"[NODE 2] Created RLContext: habit={habit_data['name']}, "
            f"sentiment={context.sentiment}, intent={context.intent}, streak={streak}"
        )

        return {
            **state,
            "habit_name": habit_data["name"],
            "current_streak": streak,
            "context": context,
            "metadata": {
                **metadata,
                "habit_data": habit_data,
                "data_fetch_success": True
            }
        }

    except Exception as e:
        logger.error(f"[NODE 2] Error fetching data: {e}", exc_info=True)
        return {
            **state,
            "error": f"Failed to fetch data: {str(e)}"
        }


async def select_action_node(state: RLAgentState) -> RLAgentState:
    """
    Node 3: Use RL agent to select best action based on context.
    """
    logger.info("[NODE 3] Selecting RL action")

    try:
        context = state.get("context")

        if not context:
            return {
                **state,
                "error": "No context available for action selection"
            }

        # Get RL agent and select action
        agent = get_rl_agent()
        action = agent.select_action(context)

        logger.info(f"[NODE 3] Selected action: {action}")

        return {
            **state,
            "selected_action": action,
            "metadata": {
                **state.get("metadata", {}),
                "action_selection_success": True
            }
        }

    except Exception as e:
        logger.error(f"[NODE 3] Error selecting action: {e}", exc_info=True)
        return {
            **state,
            "error": f"Failed to select action: {str(e)}"
        }


async def execute_action_node(state: RLAgentState) -> RLAgentState:
    """
    Node 4: Execute the selected action and generate response message.
    """
    logger.info("[NODE 4] Executing action")

    try:
        action = state.get("selected_action")
        context = state.get("context")
        habit_name = state.get("habit_name")

        if not action or not context or not habit_name:
            return {
                **state,
                "error": "Missing action, context, or habit_name"
            }

        # Create a minimal habit object for the action handler
        class MinimalHabit:
            def __init__(self, name: str):
                self.name = name

        habit = MinimalHabit(habit_name)

        # Execute action to generate message
        action_handler = get_action_handler()
        message = await action_handler.execute_action(
            action=action,
            context=context,
            habit=habit  # type: ignore
        )

        logger.info(f"[NODE 4] Generated message: {message[:100]}...")

        return {
            **state,
            "generated_message": message,
            "metadata": {
                **state.get("metadata", {}),
                "action_execution_success": True
            }
        }

    except Exception as e:
        logger.error(f"[NODE 4] Error executing action: {e}", exc_info=True)
        return {
            **state,
            "error": f"Failed to execute action: {str(e)}"
        }


async def store_interaction_node(state: RLAgentState) -> RLAgentState:
    """
    Node 5: Store the interaction in database with initial reward of 0.
    """
    logger.info("[NODE 5] Storing interaction")

    try:
        user_id = state.get("user_id")
        habit_id = state.get("habit_id")
        context = state.get("context")
        action = state.get("selected_action")

        # Validate all required fields are present
        if not user_id or not habit_id or not context or not action:
            missing = []
            if not user_id:
                missing.append("user_id")
            if not habit_id:
                missing.append("habit_id")
            if not context:
                missing.append("context")
            if not action:
                missing.append("action")

            return {
                **state,
                "error": f"Missing required data for storing interaction: {', '.join(missing)}"
            }

        # Store interaction with initial reward of 0
        interaction_id = await store_interaction(
            user_id=user_id,
            habit_id=habit_id,
            context=context,
            action=action,
            initial_reward=0.0
        )

        if not interaction_id:
            return {
                **state,
                "error": "Failed to store interaction in database"
            }

        logger.info(f"[NODE 5] Stored interaction: {interaction_id}")

        return {
            **state,
            "interaction_id": interaction_id,
            "metadata": {
                **state.get("metadata", {}),
                "interaction_stored": True
            }
        }

    except Exception as e:
        logger.error(f"[NODE 5] Error storing interaction: {e}", exc_info=True)
        return {
            **state,
            "error": f"Failed to store interaction: {str(e)}"
        }


def should_continue(state: RLAgentState) -> str:
    """
    Conditional edge: Check if we should continue or handle error.
    """
    if state.get("error"):
        return "error"
    return "continue"
