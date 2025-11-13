"""
Interaction service for managing interaction operations.
Follows repository pattern with clean separation of concerns.
"""

from typing import List, Optional, Literal
from beanie import PydanticObjectId
from datetime import datetime, timedelta

from app.models.interactions import Interaction
from app.models.users import User
from app.models.habits import Habit
from app.types.rl_context import RLContext
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class InteractionService:
    """Service class for Interaction CRUD operations using Beanie's built-in methods."""

    @staticmethod
    async def create(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
        context: RLContext,
        action: Literal["send_reminder", "send_quote", "send_tip", "stay_silent"],
        reward: float,
    ) -> Interaction:
        """
        Create a new interaction.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId
            context: RL context data
            action: Action taken
            reward: Reward value

        Returns:
            Created Interaction document

        Raises:
            ValueError: If user or habit not found
        """
        user = await User.get(user_id)
        if not user:
            raise ValueError(f"User not found: {user_id}")

        habit = await Habit.get(habit_id)
        if not habit:
            raise ValueError(f"Habit not found: {habit_id}")

        interaction = Interaction(
            user=user,  # type: ignore
            habit=habit,  # type: ignore
            context=context,
            action=action,
            reward=reward,
        )
        await interaction.insert()
        logger.info(
            f"Created interaction for user {user_id}, habit {habit_id}, action: {action} (ID: {interaction.id})"
        )
        return interaction

    @staticmethod
    async def get_by_id(interaction_id: PydanticObjectId, fetch_links: bool = False) -> Optional[Interaction]:
        """
        Get interaction by ID using Beanie's get method.

        Args:
            interaction_id: Interaction's ObjectId
            fetch_links: Whether to fetch linked documents

        Returns:
            Interaction document or None if not found
        """
        if fetch_links:
            return await Interaction.get(interaction_id, fetch_links=True)
        return await Interaction.get(interaction_id)

    @staticmethod
    async def get_by_user(
        user_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Interaction]:
        """
        Get all interactions for a user using Beanie's find method.

        Args:
            user_id: User's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Interaction documents
        """
        return await (
            Interaction.find(Interaction.user.id == user_id)  # type: ignore
            .sort(-Interaction.timestamp)  # type: ignore
            .skip(skip)
            .limit(limit)
            .to_list()
        )

    @staticmethod
    async def get_by_habit(
        habit_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Interaction]:
        """
        Get all interactions for a habit using Beanie's find method.

        Args:
            habit_id: Habit's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Interaction documents
        """
        return await (
            Interaction.find(Interaction.habit.id == habit_id)  # type: ignore
            .sort(-Interaction.timestamp)  # type: ignore
            .skip(skip)
            .limit(limit)
            .to_list()
        )

    @staticmethod
    async def get_by_user_and_habit(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Interaction]:
        """
        Get interactions for a specific user and habit using Beanie's find method.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Interaction documents
        """
        return await (
            Interaction.find(
                Interaction.user.id == user_id,  # type: ignore
                Interaction.habit.id == habit_id,  # type: ignore
            )
            .sort(-Interaction.timestamp)  # type: ignore
            .skip(skip)
            .limit(limit)
            .to_list()
        )

    @staticmethod
    async def get_by_action(
        action: Literal["send_reminder", "send_quote", "send_tip", "stay_silent"],
        skip: int = 0,
        limit: int = 100,
    ) -> List[Interaction]:
        """
        Get interactions by action type using Beanie's find method.

        Args:
            action: Action type
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Interaction documents
        """
        return await (
            Interaction.find(Interaction.action == action)
            .sort(-Interaction.timestamp)  # type: ignore
            .skip(skip)
            .limit(limit)
            .to_list()
        )

    @staticmethod
    async def get_recent(
        user_id: Optional[PydanticObjectId] = None,
        habit_id: Optional[PydanticObjectId] = None,
        days: int = 7,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Interaction]:
        """
        Get recent interactions within specified days using Beanie's find method.

        Args:
            user_id: User's ObjectId (optional)
            habit_id: Habit's ObjectId (optional)
            days: Number of days to look back
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Interaction documents
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        query = Interaction.find(Interaction.timestamp >= cutoff_date)

        if user_id:
            query = query.find(Interaction.user.id == user_id)  # type: ignore
        if habit_id:
            query = query.find(Interaction.habit.id == habit_id)  # type: ignore

        return await query.sort(-Interaction.timestamp).skip(skip).limit(limit).to_list()  # type: ignore

    @staticmethod
    async def get_all(skip: int = 0, limit: int = 100) -> List[Interaction]:
        """
        Get all interactions with pagination using Beanie's find_all method.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Interaction documents
        """
        return await (
            Interaction.find_all()
            .sort(-Interaction.timestamp)  # type: ignore
            .skip(skip)
            .limit(limit)
            .to_list()
        )

    @staticmethod
    async def delete(interaction_id: PydanticObjectId) -> bool:
        """
        Delete interaction by ID using Beanie's delete method.

        Args:
            interaction_id: Interaction's ObjectId

        Returns:
            True if deleted, False if not found
        """
        interaction = await Interaction.get(interaction_id)
        if not interaction:
            return False

        await interaction.delete()
        logger.info(f"Deleted interaction: {interaction_id}")
        return True

    @staticmethod
    async def count(
        user_id: Optional[PydanticObjectId] = None,
        habit_id: Optional[PydanticObjectId] = None,
    ) -> int:
        """
        Get count of interactions using Beanie's count method.

        Args:
            user_id: User's ObjectId (optional)
            habit_id: Habit's ObjectId (optional)

        Returns:
            Total number of interactions
        """
        query = Interaction.find()
        if user_id:
            query = query.find(Interaction.user.id == user_id)  # type: ignore
        if habit_id:
            query = query.find(Interaction.habit.id == habit_id)  # type: ignore

        return await query.count()

    @staticmethod
    async def calculate_average_reward(
        user_id: Optional[PydanticObjectId] = None,
        habit_id: Optional[PydanticObjectId] = None,
    ) -> float:
        """
        Calculate average reward for interactions.

        Args:
            user_id: User's ObjectId (optional)
            habit_id: Habit's ObjectId (optional)

        Returns:
            Average reward value
        """
        query = Interaction.find()
        if user_id:
            query = query.find(Interaction.user.id == user_id)  # type: ignore
        if habit_id:
            query = query.find(Interaction.habit.id == habit_id)  # type: ignore

        interactions = await query.to_list()
        if not interactions:
            return 0.0

        total_reward = sum(interaction.reward for interaction in interactions)
        return total_reward / len(interactions)

