"""
Action Handler Service for executing RL actions and generating responses.

Maps each RL action to actual behavior:
- send_* actions: Generate messages using LLM
- reduce_load: Modify habit goal
- switch_to_easy_variant: Suggest easier version
- stay_silent: No message
- show_dashboard_notification: Set notification flag
- schedule_future_reminder: Store reminder intent
"""

import os
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

from app.types.rl_context import RLContext
from app.models import Habit
from app.utils.logger import setup_logger
from beanie import PydanticObjectId

logger = setup_logger(__name__)


class ActionHandler:
    """Handles execution of RL actions and message generation."""

    def __init__(self):
        """Initialize with LLM for message generation."""
        api_key = os.getenv("GEMINI_API_KEY", "")
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.7  # Higher temperature for more creative messages
        )
        logger.info("ActionHandler initialized")

    async def execute_action(
        self,
        action: str,
        context: RLContext,
        habit: Habit
    ) -> str:
        """
        Execute an action and generate appropriate response.

        Args:
            action: The RL action to execute
            context: The current context
            habit: The habit document

        Returns:
            Generated message for the user
        """
        logger.info(f"Executing action '{action}' for habit '{habit.name}'")

        if action == "send_reminder":
            return await self._send_reminder(context, habit)

        elif action == "send_tip":
            return await self._send_tip(context, habit)

        elif action == "send_quote":
            return await self._send_quote(context, habit)

        elif action == "send_celebration":
            return await self._send_celebration(context, habit)

        elif action == "send_reflection_question":
            return await self._send_reflection_question(context, habit)

        elif action == "reduce_load":
            return await self._reduce_load(context, habit)

        elif action == "switch_to_easy_variant":
            return await self._switch_to_easy_variant(context, habit)

        elif action == "stay_silent":
            return await self._stay_silent(context, habit)

        elif action == "show_dashboard_notification":
            return await self._show_dashboard_notification(context, habit)

        elif action == "schedule_future_reminder":
            return await self._schedule_future_reminder(context, habit)

        else:
            logger.warning(f"Unknown action: {action}")
            return "I'm here to support you! Let me know how I can help."

    async def _send_reminder(self, context: RLContext, habit: Habit) -> str:
        """Generate a friendly reminder."""
        messages = [
            SystemMessage(content="You are a supportive habit coach. Generate a short, friendly reminder (1-2 sentences)."),
            HumanMessage(content=f"Remind the user about their habit: {habit.name}. Their current streak is {context.streak}.")
        ]

        try:
            response = await self.llm.ainvoke(messages)
            content = response.content if isinstance(response.content, str) else str(response.content)
            return content.strip()
        except Exception as e:
            logger.error(f"Error generating reminder: {e}")
            return f"Hey! Just a gentle reminder about your '{habit.name}' habit. You've got this! 💪"

    async def _send_tip(self, context: RLContext, habit: Habit) -> str:
        """Generate a practical tip."""
        sentiment_context = f"The user is feeling {context.sentiment}." if context.sentiment != "neutral" else ""

        messages = [
            SystemMessage(content="You are a habit expert. Provide ONE practical, actionable tip (2-3 sentences)."),
            HumanMessage(content=f"Give a tip for the habit: {habit.name}. {sentiment_context}")
        ]

        try:
            response = await self.llm.ainvoke(messages)
            content = response.content if isinstance(response.content, str) else str(response.content)
            return "💡 " + content.strip()
        except Exception as e:
            logger.error(f"Error generating tip: {e}")
            return f"💡 Tip: Try breaking '{habit.name}' into smaller steps. Small wins build momentum!"

    async def _send_quote(self, context: RLContext, habit: Habit) -> str:
        """Generate a motivational quote."""
        messages = [
            SystemMessage(content="You are a motivational speaker. Share ONE inspiring quote relevant to habit building (1-2 sentences)."),
            HumanMessage(content=f"Motivational quote for someone working on: {habit.name}")
        ]

        try:
            response = await self.llm.ainvoke(messages)
            content = response.content if isinstance(response.content, str) else str(response.content)
            return "✨ " + content.strip()
        except Exception as e:
            logger.error(f"Error generating quote: {e}")
            return "✨ \"Success is the sum of small efforts repeated day in and day out.\" - Robert Collier"

    async def _send_celebration(self, context: RLContext, habit: Habit) -> str:
        """Celebrate the user's progress."""
        streak = context.streak

        if streak == 0:
            return "Every journey starts with a single step. Today is your fresh start! 🌟"

        messages = [
            SystemMessage(content="You are an enthusiastic cheerleader. Celebrate the user's achievement (1-2 sentences). Be genuinely excited!"),
            HumanMessage(content=f"Celebrate their {streak}-day streak for the habit: {habit.name}")
        ]

        try:
            response = await self.llm.ainvoke(messages)
            content = response.content if isinstance(response.content, str) else str(response.content)
            return "🎉 " + content.strip()
        except Exception as e:
            logger.error(f"Error generating celebration: {e}")
            return f"🎉 Amazing! You're on a {streak}-day streak with '{habit.name}'! Keep that momentum going!"

    async def _send_reflection_question(self, context: RLContext, habit: Habit) -> str:
        """Ask a reflective question."""
        messages = [
            SystemMessage(content="You are a thoughtful coach. Ask ONE reflective question to help the user think deeper about their habit (1 sentence)."),
            HumanMessage(content=f"Reflective question about the habit: {habit.name}. User sentiment: {context.sentiment}")
        ]

        try:
            response = await self.llm.ainvoke(messages)
            content = response.content if isinstance(response.content, str) else str(response.content)
            return "🤔 " + content.strip()
        except Exception as e:
            logger.error(f"Error generating reflection question: {e}")
            return f"🤔 What's one thing that would make '{habit.name}' easier for you tomorrow?"

    async def _reduce_load(self, context: RLContext, habit: Habit) -> str:
        """Suggest reducing the habit goal temporarily."""
        current_goal = getattr(habit, 'goal', None)

        if current_goal and isinstance(current_goal, (int, float)) and current_goal > 1:
            new_goal = max(1, int(current_goal * 0.5))
            # Note: We're not actually modifying the habit here
            # In production, you'd update the Habit document
            return (
                f"I noticed you might be feeling overwhelmed. "
                f"How about we temporarily reduce your goal from {current_goal} to {new_goal}? "
                f"Small steps are still progress! 🌱"
            )

        return (
            "Remember, it's okay to start small. "
            "Even a tiny action towards your habit counts as a win! 🌱"
        )

    async def _switch_to_easy_variant(self, context: RLContext, habit: Habit) -> str:
        """Suggest an easier version of the habit."""
        messages = [
            SystemMessage(content="Suggest ONE easier variant of the user's habit (1-2 sentences). Be specific and practical."),
            HumanMessage(content=f"Easier version of: {habit.name}. User is feeling {context.sentiment}.")
        ]

        try:
            response = await self.llm.ainvoke(messages)
            content = response.content if isinstance(response.content, str) else str(response.content)
            return "💭 " + content.strip()
        except Exception as e:
            logger.error(f"Error generating easy variant: {e}")
            return f"💭 What if you try a simpler version of '{habit.name}' today? Even 5 minutes counts!"

    async def _stay_silent(self, context: RLContext, habit: Habit) -> str:
        """Return minimal/no message."""
        return "I'm here when you need me. You've got this! 👍"

    async def _show_dashboard_notification(self, context: RLContext, habit: Habit) -> str:
        """Indicate a dashboard notification."""
        return (
            f"Check your dashboard for insights about '{habit.name}'. "
            f"Your {context.streak}-day streak is looking great! 📊"
        )

    async def _schedule_future_reminder(self, context: RLContext, habit: Habit) -> str:
        """Acknowledge future reminder scheduling."""
        time_map = {
            "morning": "tomorrow morning",
            "afternoon": "tomorrow afternoon",
            "evening": "tomorrow evening",
            "night": "tomorrow night",
            "unknown": "later"
        }

        when = time_map.get(context.time_of_day, "later")

        return (
            f"I'll check in with you about '{habit.name}' {when}. "
            f"Keep up the great work! ⏰"
        )


# Singleton
_action_handler: Optional[ActionHandler] = None


def get_action_handler() -> ActionHandler:
    """Get or create the action handler instance."""
    global _action_handler
    if _action_handler is None:
        _action_handler = ActionHandler()
    return _action_handler
