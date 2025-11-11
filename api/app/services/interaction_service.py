"""
Interaction service for managing interaction operations.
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
    """Service class for Interaction CRUD operations."""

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
        """
        try:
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
        except Exception as e:
            logger.error(
                f"Error creating interaction for user {user_id}, habit {habit_id}: {e}",
                exc_info=True,
            )
            raise

    @staticmethod
    async def get_by_id(interaction_id: PydanticObjectId, fetch_links: bool = False) -> Optional[Interaction]:
        """
        Get interaction by ID.

        Args:
            interaction_id: Interaction's ObjectId
            fetch_links: Whether to fetch linked documents

        Returns:
            Interaction document or None if not found
        """
        try:
            if fetch_links:
                interaction = await Interaction.get(interaction_id, fetch_links=True)
            else:
                interaction = await Interaction.get(interaction_id)

            if interaction:
                logger.debug(f"Retrieved interaction by ID: {interaction_id}")
            else:
                logger.warning(f"Interaction not found: {interaction_id}")
            return interaction
        except Exception as e:
            logger.error(f"Error getting interaction {interaction_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_user(
        user_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Interaction]:
        """
        Get all interactions for a user.

        Args:
            user_id: User's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Interaction documents
        """
        try:
            interactions = (
                await Interaction.find(Interaction.user.id == user_id)  # type: ignore
                .sort(-Interaction.timestamp)  # type: ignore
                .skip(skip)
                .limit(limit)
                .to_list()
            )
            logger.debug(f"Retrieved {len(interactions)} interactions for user {user_id}")
            return interactions
        except Exception as e:
            logger.error(f"Error getting interactions for user {user_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_habit(
        habit_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Interaction]:
        """
        Get all interactions for a habit.

        Args:
            habit_id: Habit's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Interaction documents
        """
        try:
            interactions = (
                await Interaction.find(Interaction.habit.id == habit_id)  # type: ignore
                .sort(-Interaction.timestamp)  # type: ignore
                .skip(skip)
                .limit(limit)
                .to_list()
            )
            logger.debug(f"Retrieved {len(interactions)} interactions for habit {habit_id}")
            return interactions
        except Exception as e:
            logger.error(f"Error getting interactions for habit {habit_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_user_and_habit(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Interaction]:
        """
        Get interactions for a specific user and habit.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Interaction documents
        """
        try:
            interactions = (
                await Interaction.find(
                    Interaction.user.id == user_id,  # type: ignore
                    Interaction.habit.id == habit_id,  # type: ignore
                )
                .sort(-Interaction.timestamp)  # type: ignore
                .skip(skip)
                .limit(limit)
                .to_list()
            )
            logger.debug(
                f"Retrieved {len(interactions)} interactions for user {user_id} and habit {habit_id}"
            )
            return interactions
        except Exception as e:
            logger.error(
                f"Error getting interactions for user {user_id} and habit {habit_id}: {e}",
                exc_info=True,
            )
            raise

    @staticmethod
    async def get_by_action(
        action: Literal["send_reminder", "send_quote", "send_tip", "stay_silent"],
        skip: int = 0,
        limit: int = 100,
    ) -> List[Interaction]:
        """
        Get interactions by action type.

        Args:
            action: Action type
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Interaction documents
        """
        try:
            interactions = (
                await Interaction.find(Interaction.action == action)
                .sort(-Interaction.timestamp)  # type: ignore
                .skip(skip)
                .limit(limit)
                .to_list()
            )
            logger.debug(f"Retrieved {len(interactions)} interactions for action {action}")
            return interactions
        except Exception as e:
            logger.error(f"Error getting interactions by action {action}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_recent(
        user_id: Optional[PydanticObjectId] = None,
        habit_id: Optional[PydanticObjectId] = None,
        days: int = 7,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Interaction]:
        """
        Get recent interactions within specified days.

        Args:
            user_id: User's ObjectId (optional)
            habit_id: Habit's ObjectId (optional)
            days: Number of days to look back
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Interaction documents
        """
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            query = Interaction.find(Interaction.timestamp >= cutoff_date)

            if user_id:
                query = query.find(Interaction.user.id == user_id)  # type: ignore
            if habit_id:
                query = query.find(Interaction.habit.id == habit_id)  # type: ignore

            interactions = await query.sort(-Interaction.timestamp).skip(skip).limit(limit).to_list()  # type: ignore
            logger.debug(f"Retrieved {len(interactions)} recent interactions (last {days} days)")
            return interactions
        except Exception as e:
            logger.error(f"Error getting recent interactions: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_all(skip: int = 0, limit: int = 100) -> List[Interaction]:
        """
        Get all interactions with pagination.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Interaction documents
        """
        try:
            interactions = (
                await Interaction.find_all()
                .sort(-Interaction.timestamp)  # type: ignore
                .skip(skip)
                .limit(limit)
                .to_list()
            )
            logger.debug(f"Retrieved {len(interactions)} interactions (skip={skip}, limit={limit})")
            return interactions
        except Exception as e:
            logger.error(f"Error getting all interactions: {e}", exc_info=True)
            raise

    @staticmethod
    async def delete(interaction_id: PydanticObjectId) -> bool:
        """
        Delete interaction by ID.

        Args:
            interaction_id: Interaction's ObjectId

        Returns:
            True if deleted, False if not found
        """
        try:
            interaction = await Interaction.get(interaction_id)
            if not interaction:
                logger.warning(f"Interaction not found for deletion: {interaction_id}")
                return False

            await interaction.delete()
            logger.info(f"Deleted interaction: {interaction_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting interaction {interaction_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def count(
        user_id: Optional[PydanticObjectId] = None,
        habit_id: Optional[PydanticObjectId] = None,
    ) -> int:
        """
        Get count of interactions, optionally filtered by user and/or habit.

        Args:
            user_id: User's ObjectId (optional)
            habit_id: Habit's ObjectId (optional)

        Returns:
            Total number of interactions
        """
        try:
            query = Interaction.find()
            if user_id:
                query = query.find(Interaction.user.id == user_id)  # type: ignore
            if habit_id:
                query = query.find(Interaction.habit.id == habit_id)  # type: ignore

            count = await query.count()
            logger.debug(f"Total interactions count: {count}")
            return count
        except Exception as e:
            logger.error(f"Error counting interactions: {e}", exc_info=True)
            raise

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
        try:
            query = Interaction.find()
            if user_id:
                query = query.find(Interaction.user.id == user_id)  # type: ignore
            if habit_id:
                query = query.find(Interaction.habit.id == habit_id)  # type: ignore

            interactions = await query.to_list()
            if not interactions:
                return 0.0

            total_reward = sum(interaction.reward for interaction in interactions)
            avg_reward = total_reward / len(interactions)
            logger.debug(f"Average reward: {avg_reward:.4f}")
            return avg_reward
        except Exception as e:
            logger.error(f"Error calculating average reward: {e}", exc_info=True)
            raise
