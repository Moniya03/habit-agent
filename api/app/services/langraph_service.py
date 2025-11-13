"""
LangGraph service for parsing user messages into structured RL context.

Uses LangChain + Gemini to extract:
- habit_name
- sentiment
- intent
- time_of_day
- streak (fetched from DB)

Pipeline:
1. parse_message_node: Use LLM to parse raw message
2. normalize_context_node: Validate and enrich with DB data
3. output_context_node: Return final RLContext
"""

import json
import os
from typing import Dict, Any, TypedDict, Optional
from datetime import datetime

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END

from app.types.rl_context import RLContext
from app.models import User, Habit, ProgressLog
from app.utils.logger import setup_logger
from beanie import PydanticObjectId

logger = setup_logger(__name__)


# State for the LangGraph pipeline
class ParserState(TypedDict):
    """State passed through the LangGraph pipeline."""
    message: str
    user_id: str
    habit_id: str
    habit_name: str
    raw_context: Dict[str, Any]
    rl_context: Optional[RLContext]
    error: Optional[str]


class LangGraphService:
    """
    Service for parsing user messages using LangGraph + Gemini.
    """

    def __init__(self):
        """Initialize the LLM and build the graph."""
        # Get Gemini API key from environment
        api_key = os.getenv("GEMINI_API_KEY", "")
        if not api_key:
            logger.warning("GEMINI_API_KEY not set. LangGraph parsing will fail.")

        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.3
        )

        # Build the graph
        self.graph = self._build_graph()
        logger.info("LangGraph service initialized")

    def _build_graph(self):
        """Build the LangGraph pipeline."""
        workflow = StateGraph(ParserState)

        # Add nodes
        workflow.add_node("parse_message", self._parse_message_node)
        workflow.add_node("normalize_context", self._normalize_context_node)
        workflow.add_node("output_context", self._output_context_node)

        # Define edges
        workflow.set_entry_point("parse_message")
        workflow.add_edge("parse_message", "normalize_context")
        workflow.add_edge("normalize_context", "output_context")
        workflow.add_edge("output_context", END)

        return workflow.compile()

    async def _parse_message_node(self, state: ParserState) -> ParserState:
        """
        Node 1: Parse the user message using Gemini LLM.
        Extract sentiment, intent, and time_of_day.
        """
        message = state["message"]
        habit_name = state["habit_name"]

        logger.info(f"Parsing message: '{message}' for habit: '{habit_name}'")

        system_prompt = """You are an expert at understanding user emotions and intentions in the context of habit tracking.

Analyze the user's message and extract:
1. sentiment: One of [positive, negative, neutral, frustrated, motivated]
2. intent: One of [check_in, seek_help, report_progress, ask_question, celebrate]
3. time_of_day: One of [morning, afternoon, evening, night, unknown]

Return ONLY a valid JSON object with these three fields. No extra text.

Example output:
{"sentiment": "frustrated", "intent": "seek_help", "time_of_day": "evening"}"""

        try:
            response = await self.llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"Habit: {habit_name}\nUser message: {message}")
            ])

            # Parse JSON response
            content = response.content if isinstance(response.content, str) else str(response.content)
            raw_context = json.loads(content.strip())
            state["raw_context"] = raw_context
            logger.info(f"Parsed context: {raw_context}")

        except Exception as e:
            logger.error(f"Error parsing message: {e}")
            state["error"] = str(e)
            state["raw_context"] = {
                "sentiment": "neutral",
                "intent": "check_in",
                "time_of_day": "unknown"
            }

        return state

    async def _normalize_context_node(self, state: ParserState) -> ParserState:
        """
        Node 2: Normalize and enrich the context with database data.
        Fetch the current streak from ProgressLog.
        """
        try:
            user_id = PydanticObjectId(state["user_id"])
            habit_id = PydanticObjectId(state["habit_id"])

            # Fetch current streak
            # Get most recent progress log for this user-habit
            recent_log = await ProgressLog.find(
                ProgressLog.user.ref.id == user_id,
                ProgressLog.habit.ref.id == habit_id
            ).sort("-log_date").first_or_none()

            streak = recent_log.streak if recent_log else 0

            logger.info(f"Fetched streak: {streak} for user {user_id}, habit {habit_id}")

            # Create RLContext
            raw = state["raw_context"]
            rl_context = RLContext(
                habit_name=state["habit_name"],
                sentiment=raw.get("sentiment", "neutral"),
                intent=raw.get("intent", "check_in"),
                time_of_day=raw.get("time_of_day", "unknown"),
                streak=streak
            )

            state["rl_context"] = rl_context
            logger.info(f"Normalized context: {rl_context.model_dump()}")

        except Exception as e:
            logger.error(f"Error normalizing context: {e}")
            state["error"] = str(e)

        return state

    async def _output_context_node(self, state: ParserState) -> ParserState:
        """
        Node 3: Final output node.
        Just logs and returns the state.
        """
        if state.get("rl_context"):
            logger.info("LangGraph pipeline completed successfully")
        else:
            logger.error("LangGraph pipeline failed to produce RLContext")

        return state

    async def run_langraph(
        self,
        message: str,
        user_id: str,
        habit_id: str,
        habit_name: str
    ) -> RLContext:
        """
        Run the full LangGraph pipeline.

        Args:
            message: Raw user message
            user_id: User ID (as string)
            habit_id: Habit ID (as string)
            habit_name: Name of the habit

        Returns:
            RLContext with parsed and enriched data

        Raises:
            ValueError: If parsing fails
        """
        initial_state: ParserState = {
            "message": message,
            "user_id": user_id,
            "habit_id": habit_id,
            "habit_name": habit_name,
            "raw_context": {},
            "rl_context": None,
            "error": None
        }

        # Run the graph
        final_state = await self.graph.ainvoke(initial_state)

        if final_state.get("error"):
            raise ValueError(f"LangGraph parsing failed: {final_state['error']}")

        if not final_state.get("rl_context"):
            raise ValueError("LangGraph failed to produce RLContext")

        return final_state["rl_context"]


# Singleton instance
_langraph_service: Optional[LangGraphService] = None


def get_langraph_service() -> LangGraphService:
    """Get or create the singleton LangGraph service."""
    global _langraph_service
    if _langraph_service is None:
        _langraph_service = LangGraphService()
    return _langraph_service
