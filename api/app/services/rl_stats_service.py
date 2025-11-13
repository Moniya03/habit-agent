"""
RL stats service for managing reinforcement learning statistics operations.
Follows repository pattern with clean separation of concerns.
"""

from typing import List, Optional
from beanie import PydanticObjectId
from datetime import datetime

from app.models.rl_stats import RLStats
from app.models.users import User
from app.models.habits import Habit
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class RLStatsService:
    """Service class for RLStats CRUD operations using Beanie's built-in methods."""

    @staticmethod
    async def create(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
        total_interactions: int = 0,
        average_reward: float = 0.0,
        best_action: Optional[str] = None,
    ) -> RLStats:
        """
        Create new RL stats record.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId
            total_interactions: Total number of interactions
            average_reward: Average reward value
            best_action: Best performing action

        Returns:
            Created RLStats document

        Raises:
            ValueError: If user or habit not found
        """
        user = await User.get(user_id)
        if not user:
            raise ValueError(f"User not found: {user_id}")

        habit = await Habit.get(habit_id)
        if not habit:
            raise ValueError(f"Habit not found: {habit_id}")

        rl_stats = RLStats(
            user=user,  # type: ignore
            habit=habit,  # type: ignore
            total_interactions=total_interactions,
            average_reward=average_reward,
            best_action=best_action,
        )
        await rl_stats.insert()
        logger.info(f"Created RL stats for user {user_id}, habit {habit_id} (ID: {rl_stats.id})")
        return rl_stats

    @staticmethod
    async def get_by_id(stats_id: PydanticObjectId, fetch_links: bool = False) -> Optional[RLStats]:
        """
        Get RL stats by ID using Beanie's get method.

        Args:
            stats_id: RLStats ObjectId
            fetch_links: Whether to fetch linked documents

        Returns:
            RLStats document or None if not found
        """
        if fetch_links:
            return await RLStats.get(stats_id, fetch_links=True)
        return await RLStats.get(stats_id)

    @staticmethod
    async def get_by_user(
        user_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[RLStats]:
        """
        Get all RL stats for a user using Beanie's find method.

        Args:
            user_id: User's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of RLStats documents
        """
        return await (
            RLStats.find(RLStats.user.id == user_id)  # type: ignore
            .sort(-RLStats.updated_at)  # type: ignore
            .skip(skip)
            .limit(limit)
            .to_list()
        )

    @staticmethod
    async def get_by_habit(
        habit_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[RLStats]:
        """
        Get all RL stats for a habit using Beanie's find method.

        Args:
            habit_id: Habit's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of RLStats documents
        """
        return await (
            RLStats.find(RLStats.habit.id == habit_id)  # type: ignore
            .sort(-RLStats.updated_at)  # type: ignore
            .skip(skip)
            .limit(limit)
            .to_list()
        )

    @staticmethod
    async def get_by_user_and_habit(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
    ) -> Optional[RLStats]:
        """
        Get RL stats for a specific user and habit combination using Beanie's find_one method.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId

        Returns:
            RLStats document or None if not found
        """
        return await RLStats.find_one(
            RLStats.user.id == user_id,  # type: ignore
            RLStats.habit.id == habit_id,  # type: ignore
        )

    @staticmethod
    async def get_all(skip: int = 0, limit: int = 100) -> List[RLStats]:
        """
        Get all RL stats with pagination using Beanie's find_all method.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of RLStats documents
        """
        return await (
            RLStats.find_all()
            .sort(-RLStats.updated_at)  # type: ignore
            .skip(skip)
            .limit(limit)
            .to_list()
        )

    @staticmethod
    async def update(stats_id: PydanticObjectId, update_data: dict) -> Optional[RLStats]:
        """
        Update RL stats fields using Beanie's save method.

        Args:
            stats_id: RLStats ObjectId
            update_data: Dictionary of fields to update

        Returns:
            Updated RLStats document or None if not found
        """
        stats = await RLStats.get(stats_id)
        if not stats:
            return None

        # Update only provided fields
        stats.updated_at = datetime.utcnow()
        for key, value in update_data.items():
            if hasattr(stats, key) and key not in ['id', 'user', 'habit']:
                setattr(stats, key, value)

        await stats.save()
        logger.info(f"Updated RL stats: {stats_id}")
        return stats

    @staticmethod
    async def upsert(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
        total_interactions: int,
        average_reward: float,
        best_action: Optional[str] = None,
    ) -> RLStats:
        """
        Create or update RL stats for a user-habit pair.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId
            total_interactions: Total interactions value
            average_reward: Average reward value
            best_action: Best action value

        Returns:
            Created or updated RLStats document
        """
        stats = await RLStatsService.get_by_user_and_habit(user_id, habit_id)

        if stats:
            # Update existing
            stats.total_interactions = total_interactions
            stats.average_reward = average_reward
            stats.best_action = best_action
            stats.updated_at = datetime.utcnow()
            await stats.save()
            logger.info(f"Updated existing RL stats for user {user_id}, habit {habit_id}")
        else:
            # Create new
            stats = await RLStatsService.create(
                user_id=user_id,
                habit_id=habit_id,
                total_interactions=total_interactions,
                average_reward=average_reward,
                best_action=best_action,
            )
            logger.info(f"Created new RL stats for user {user_id}, habit {habit_id}")

        return stats

    @staticmethod
    async def delete(stats_id: PydanticObjectId) -> bool:
        """
        Delete RL stats by ID using Beanie's delete method.

        Args:
            stats_id: RLStats ObjectId

        Returns:
            True if deleted, False if not found
        """
        stats = await RLStats.get(stats_id)
        if not stats:
            return False

        await stats.delete()
        logger.info(f"Deleted RL stats: {stats_id}")
        return True

    @staticmethod
    async def count(
        user_id: Optional[PydanticObjectId] = None,
        habit_id: Optional[PydanticObjectId] = None,
    ) -> int:
        """
        Get count of RL stats records using Beanie's count method.

        Args:
            user_id: User's ObjectId (optional)
            habit_id: Habit's ObjectId (optional)

        Returns:
            Total number of RL stats records
        """
        query = RLStats.find()
        if user_id:
            query = query.find(RLStats.user.id == user_id)  # type: ignore
        if habit_id:
            query = query.find(RLStats.habit.id == habit_id)  # type: ignore

        return await query.count()
