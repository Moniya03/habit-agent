"""
RL stats service for managing reinforcement learning statistics operations.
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
    """Service class for RLStats CRUD operations."""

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
        """
        try:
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
            logger.info(
                f"Created RL stats for user {user_id}, habit {habit_id} (ID: {rl_stats.id})"
            )
            return rl_stats
        except Exception as e:
            logger.error(
                f"Error creating RL stats for user {user_id}, habit {habit_id}: {e}",
                exc_info=True,
            )
            raise

    @staticmethod
    async def get_by_id(stats_id: PydanticObjectId, fetch_links: bool = False) -> Optional[RLStats]:
        """
        Get RL stats by ID.

        Args:
            stats_id: RLStats ObjectId
            fetch_links: Whether to fetch linked documents

        Returns:
            RLStats document or None if not found
        """
        try:
            if fetch_links:
                stats = await RLStats.get(stats_id, fetch_links=True)
            else:
                stats = await RLStats.get(stats_id)

            if stats:
                logger.debug(f"Retrieved RL stats by ID: {stats_id}")
            else:
                logger.warning(f"RL stats not found: {stats_id}")
            return stats
        except Exception as e:
            logger.error(f"Error getting RL stats {stats_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_user(
        user_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[RLStats]:
        """
        Get all RL stats for a user.

        Args:
            user_id: User's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of RLStats documents
        """
        try:
            stats = (
                await RLStats.find(RLStats.user.id == user_id)  # type: ignore
                .sort(-RLStats.updated_at)  # type: ignore
                .skip(skip)
                .limit(limit)
                .to_list()
            )
            logger.debug(f"Retrieved {len(stats)} RL stats for user {user_id}")
            return stats
        except Exception as e:
            logger.error(f"Error getting RL stats for user {user_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_habit(
        habit_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[RLStats]:
        """
        Get all RL stats for a habit.

        Args:
            habit_id: Habit's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of RLStats documents
        """
        try:
            stats = (
                await RLStats.find(RLStats.habit.id == habit_id)  # type: ignore
                .sort(-RLStats.updated_at)  # type: ignore
                .skip(skip)
                .limit(limit)
                .to_list()
            )
            logger.debug(f"Retrieved {len(stats)} RL stats for habit {habit_id}")
            return stats
        except Exception as e:
            logger.error(f"Error getting RL stats for habit {habit_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_user_and_habit(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
    ) -> Optional[RLStats]:
        """
        Get RL stats for a specific user and habit combination.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId

        Returns:
            RLStats document or None if not found
        """
        try:
            stats = await RLStats.find_one(
                RLStats.user.id == user_id,  # type: ignore
                RLStats.habit.id == habit_id,  # type: ignore
            )
            if stats:
                logger.debug(f"Retrieved RL stats for user {user_id} and habit {habit_id}")
            else:
                logger.warning(f"RL stats not found for user {user_id} and habit {habit_id}")
            return stats
        except Exception as e:
            logger.error(
                f"Error getting RL stats for user {user_id} and habit {habit_id}: {e}",
                exc_info=True,
            )
            raise

    @staticmethod
    async def get_all(skip: int = 0, limit: int = 100) -> List[RLStats]:
        """
        Get all RL stats with pagination.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of RLStats documents
        """
        try:
            stats = (
                await RLStats.find_all()
                .sort(-RLStats.updated_at)  # type: ignore
                .skip(skip)
                .limit(limit)
                .to_list()
            )
            logger.debug(f"Retrieved {len(stats)} RL stats (skip={skip}, limit={limit})")
            return stats
        except Exception as e:
            logger.error(f"Error getting all RL stats: {e}", exc_info=True)
            raise

    @staticmethod
    async def update(stats_id: PydanticObjectId, **kwargs) -> Optional[RLStats]:
        """
        Update RL stats fields.

        Args:
            stats_id: RLStats ObjectId
            **kwargs: Fields to update

        Returns:
            Updated RLStats document or None if not found
        """
        try:
            stats = await RLStats.get(stats_id)
            if not stats:
                logger.warning(f"RL stats not found for update: {stats_id}")
                return None

            for key, value in kwargs.items():
                if hasattr(stats, key):
                    setattr(stats, key, value)

            # Update the timestamp
            stats.updated_at = datetime.utcnow()
            await stats.save()
            logger.info(f"Updated RL stats: {stats_id}")
            return stats
        except Exception as e:
            logger.error(f"Error updating RL stats {stats_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def update_by_user_and_habit(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
        total_interactions: Optional[int] = None,
        average_reward: Optional[float] = None,
        best_action: Optional[str] = None,
    ) -> Optional[RLStats]:
        """
        Update RL stats for a specific user and habit.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId
            total_interactions: New total interactions value
            average_reward: New average reward value
            best_action: New best action value

        Returns:
            Updated RLStats document or None if not found
        """
        try:
            stats = await RLStatsService.get_by_user_and_habit(user_id, habit_id)
            if not stats:
                logger.warning(
                    f"RL stats not found for update: user {user_id}, habit {habit_id}"
                )
                return None

            if total_interactions is not None:
                stats.total_interactions = total_interactions
            if average_reward is not None:
                stats.average_reward = average_reward
            if best_action is not None:
                stats.best_action = best_action

            stats.updated_at = datetime.utcnow()
            await stats.save()
            logger.info(f"Updated RL stats for user {user_id}, habit {habit_id}")
            return stats
        except Exception as e:
            logger.error(
                f"Error updating RL stats for user {user_id}, habit {habit_id}: {e}",
                exc_info=True,
            )
            raise

    @staticmethod
    async def increment_interactions(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
        count: int = 1,
    ) -> Optional[RLStats]:
        """
        Increment total interactions count.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId
            count: Number to increment by (default: 1)

        Returns:
            Updated RLStats document or None if not found
        """
        try:
            stats = await RLStatsService.get_by_user_and_habit(user_id, habit_id)
            if not stats:
                logger.warning(
                    f"RL stats not found for increment: user {user_id}, habit {habit_id}"
                )
                return None

            stats.total_interactions += count
            stats.updated_at = datetime.utcnow()
            await stats.save()
            logger.info(
                f"Incremented interactions for user {user_id}, habit {habit_id} by {count}"
            )
            return stats
        except Exception as e:
            logger.error(
                f"Error incrementing interactions for user {user_id}, habit {habit_id}: {e}",
                exc_info=True,
            )
            raise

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
        try:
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
        except Exception as e:
            logger.error(
                f"Error upserting RL stats for user {user_id}, habit {habit_id}: {e}",
                exc_info=True,
            )
            raise

    @staticmethod
    async def delete(stats_id: PydanticObjectId) -> bool:
        """
        Delete RL stats by ID.

        Args:
            stats_id: RLStats ObjectId

        Returns:
            True if deleted, False if not found
        """
        try:
            stats = await RLStats.get(stats_id)
            if not stats:
                logger.warning(f"RL stats not found for deletion: {stats_id}")
                return False

            await stats.delete()
            logger.info(f"Deleted RL stats: {stats_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting RL stats {stats_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def delete_by_user_and_habit(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
    ) -> bool:
        """
        Delete RL stats for a specific user and habit.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId

        Returns:
            True if deleted, False if not found
        """
        try:
            stats = await RLStatsService.get_by_user_and_habit(user_id, habit_id)
            if not stats:
                logger.warning(
                    f"RL stats not found for deletion: user {user_id}, habit {habit_id}"
                )
                return False

            await stats.delete()
            logger.info(f"Deleted RL stats for user {user_id}, habit {habit_id}")
            return True
        except Exception as e:
            logger.error(
                f"Error deleting RL stats for user {user_id}, habit {habit_id}: {e}",
                exc_info=True,
            )
            raise

    @staticmethod
    async def count(
        user_id: Optional[PydanticObjectId] = None,
        habit_id: Optional[PydanticObjectId] = None,
    ) -> int:
        """
        Get count of RL stats records, optionally filtered.

        Args:
            user_id: User's ObjectId (optional)
            habit_id: Habit's ObjectId (optional)

        Returns:
            Total number of RL stats records
        """
        try:
            query = RLStats.find()
            if user_id:
                query = query.find(RLStats.user.id == user_id)  # type: ignore
            if habit_id:
                query = query.find(RLStats.habit.id == habit_id)  # type: ignore

            count = await query.count()
            logger.debug(f"Total RL stats count: {count}")
            return count
        except Exception as e:
            logger.error(f"Error counting RL stats: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_top_performers(limit: int = 10) -> List[RLStats]:
        """
        Get top performing RL stats by average reward.

        Args:
            limit: Maximum number of records to return

        Returns:
            List of top performing RLStats documents
        """
        try:
            stats = (
                await RLStats.find_all()
                .sort(-RLStats.average_reward)  # type: ignore
                .limit(limit)
                .to_list()
            )
            logger.debug(f"Retrieved top {len(stats)} performing RL stats")
            return stats
        except Exception as e:
            logger.error(f"Error getting top performers: {e}", exc_info=True)
            raise
