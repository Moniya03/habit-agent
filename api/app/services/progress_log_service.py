"""
Progress log service for managing progress tracking operations.
"""

from typing import List, Optional
from beanie import PydanticObjectId
from datetime import datetime, date, timedelta

from app.models.progress_logs import ProgressLog
from app.models.users import User
from app.models.habits import Habit
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class ProgressLogService:
    """Service class for ProgressLog CRUD operations."""

    @staticmethod
    async def create(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
        completed: bool,
        log_date: Optional[date] = None,
        streak: int = 0,
        sentiment: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> ProgressLog:
        """
        Create a new progress log.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId
            completed: Whether habit was completed
            log_date: Date of the log (default: today)
            streak: Current streak count
            sentiment: User's sentiment/mood
            notes: Optional notes or reflections

        Returns:
            Created ProgressLog document
        """
        try:
            user = await User.get(user_id)
            if not user:
                raise ValueError(f"User not found: {user_id}")

            habit = await Habit.get(habit_id)
            if not habit:
                raise ValueError(f"Habit not found: {habit_id}")

            progress_log = ProgressLog(
                user=user,  # type: ignore
                habit=habit,  # type: ignore
                log_date=log_date or date.today(),
                completed=completed,
                streak=streak,
                sentiment=sentiment,
                notes=notes,
            )
            await progress_log.insert()
            logger.info(
                f"Created progress log for user {user_id}, habit {habit_id}, "
                f"completed: {completed} (ID: {progress_log.id})"
            )
            return progress_log
        except Exception as e:
            logger.error(
                f"Error creating progress log for user {user_id}, habit {habit_id}: {e}",
                exc_info=True,
            )
            raise

    @staticmethod
    async def get_by_id(log_id: PydanticObjectId, fetch_links: bool = False) -> Optional[ProgressLog]:
        """
        Get progress log by ID.

        Args:
            log_id: ProgressLog's ObjectId
            fetch_links: Whether to fetch linked documents

        Returns:
            ProgressLog document or None if not found
        """
        try:
            if fetch_links:
                log = await ProgressLog.get(log_id, fetch_links=True)
            else:
                log = await ProgressLog.get(log_id)

            if log:
                logger.debug(f"Retrieved progress log by ID: {log_id}")
            else:
                logger.warning(f"Progress log not found: {log_id}")
            return log
        except Exception as e:
            logger.error(f"Error getting progress log {log_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_user(
        user_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ProgressLog]:
        """
        Get all progress logs for a user.

        Args:
            user_id: User's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of ProgressLog documents
        """
        try:
            logs = (
                await ProgressLog.find(ProgressLog.user.id == user_id)  # type: ignore
                .sort(-ProgressLog.log_date)  # type: ignore
                .skip(skip)
                .limit(limit)
                .to_list()
            )
            logger.debug(f"Retrieved {len(logs)} progress logs for user {user_id}")
            return logs
        except Exception as e:
            logger.error(f"Error getting progress logs for user {user_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_habit(
        habit_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ProgressLog]:
        """
        Get all progress logs for a habit.

        Args:
            habit_id: Habit's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of ProgressLog documents
        """
        try:
            logs = (
                await ProgressLog.find(ProgressLog.habit.id == habit_id)  # type: ignore
                .sort(-ProgressLog.log_date)  # type: ignore
                .skip(skip)
                .limit(limit)
                .to_list()
            )
            logger.debug(f"Retrieved {len(logs)} progress logs for habit {habit_id}")
            return logs
        except Exception as e:
            logger.error(f"Error getting progress logs for habit {habit_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_user_and_habit(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ProgressLog]:
        """
        Get progress logs for a specific user and habit.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of ProgressLog documents
        """
        try:
            logs = (
                await ProgressLog.find(
                    ProgressLog.user.id == user_id,  # type: ignore
                    ProgressLog.habit.id == habit_id,  # type: ignore
                )
                .sort(-ProgressLog.log_date)  # type: ignore
                .skip(skip)
                .limit(limit)
                .to_list()
            )
            logger.debug(f"Retrieved {len(logs)} progress logs for user {user_id} and habit {habit_id}")
            return logs
        except Exception as e:
            logger.error(
                f"Error getting progress logs for user {user_id} and habit {habit_id}: {e}",
                exc_info=True,
            )
            raise

    @staticmethod
    async def get_by_date_range(
        start_date: date,
        end_date: date,
        user_id: Optional[PydanticObjectId] = None,
        habit_id: Optional[PydanticObjectId] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ProgressLog]:
        """
        Get progress logs within a date range.

        Args:
            start_date: Start date of range
            end_date: End date of range
            user_id: User's ObjectId (optional)
            habit_id: Habit's ObjectId (optional)
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of ProgressLog documents
        """
        try:
            query = ProgressLog.find(
                ProgressLog.log_date >= start_date,
                ProgressLog.log_date <= end_date,
            )

            if user_id:
                query = query.find(ProgressLog.user.id == user_id)  # type: ignore
            if habit_id:
                query = query.find(ProgressLog.habit.id == habit_id)  # type: ignore

            logs = await query.sort(-ProgressLog.log_date).skip(skip).limit(limit).to_list()  # type: ignore
            logger.debug(
                f"Retrieved {len(logs)} progress logs between {start_date} and {end_date}"
            )
            return logs
        except Exception as e:
            logger.error(f"Error getting progress logs by date range: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_completion_status(
        completed: bool,
        user_id: Optional[PydanticObjectId] = None,
        habit_id: Optional[PydanticObjectId] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ProgressLog]:
        """
        Get progress logs by completion status.

        Args:
            completed: Completion status to filter
            user_id: User's ObjectId (optional)
            habit_id: Habit's ObjectId (optional)
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of ProgressLog documents
        """
        try:
            query = ProgressLog.find(ProgressLog.completed == completed)

            if user_id:
                query = query.find(ProgressLog.user.id == user_id)  # type: ignore
            if habit_id:
                query = query.find(ProgressLog.habit.id == habit_id)  # type: ignore

            logs = await query.sort(-ProgressLog.log_date).skip(skip).limit(limit).to_list()  # type: ignore
            logger.debug(f"Retrieved {len(logs)} progress logs with completed={completed}")
            return logs
        except Exception as e:
            logger.error(f"Error getting progress logs by completion status: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_recent(
        user_id: Optional[PydanticObjectId] = None,
        habit_id: Optional[PydanticObjectId] = None,
        days: int = 7,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ProgressLog]:
        """
        Get recent progress logs within specified days.

        Args:
            user_id: User's ObjectId (optional)
            habit_id: Habit's ObjectId (optional)
            days: Number of days to look back
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of ProgressLog documents
        """
        try:
            cutoff_date = date.today() - timedelta(days=days)
            query = ProgressLog.find(ProgressLog.log_date >= cutoff_date)

            if user_id:
                query = query.find(ProgressLog.user.id == user_id)  # type: ignore
            if habit_id:
                query = query.find(ProgressLog.habit.id == habit_id)  # type: ignore

            logs = await query.sort(-ProgressLog.log_date).skip(skip).limit(limit).to_list()  # type: ignore
            logger.debug(f"Retrieved {len(logs)} recent progress logs (last {days} days)")
            return logs
        except Exception as e:
            logger.error(f"Error getting recent progress logs: {e}", exc_info=True)
            raise

    @staticmethod
    async def update(log_id: PydanticObjectId, **kwargs) -> Optional[ProgressLog]:
        """
        Update progress log fields.

        Args:
            log_id: ProgressLog's ObjectId
            **kwargs: Fields to update

        Returns:
            Updated ProgressLog document or None if not found
        """
        try:
            log = await ProgressLog.get(log_id)
            if not log:
                logger.warning(f"Progress log not found for update: {log_id}")
                return None

            for key, value in kwargs.items():
                if hasattr(log, key):
                    setattr(log, key, value)

            await log.save()
            logger.info(f"Updated progress log: {log_id}")
            return log
        except Exception as e:
            logger.error(f"Error updating progress log {log_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def delete(log_id: PydanticObjectId) -> bool:
        """
        Delete progress log by ID.

        Args:
            log_id: ProgressLog's ObjectId

        Returns:
            True if deleted, False if not found
        """
        try:
            log = await ProgressLog.get(log_id)
            if not log:
                logger.warning(f"Progress log not found for deletion: {log_id}")
                return False

            await log.delete()
            logger.info(f"Deleted progress log: {log_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting progress log {log_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def count(
        user_id: Optional[PydanticObjectId] = None,
        habit_id: Optional[PydanticObjectId] = None,
        completed: Optional[bool] = None,
    ) -> int:
        """
        Get count of progress logs, optionally filtered.

        Args:
            user_id: User's ObjectId (optional)
            habit_id: Habit's ObjectId (optional)
            completed: Completion status filter (optional)

        Returns:
            Total number of progress logs
        """
        try:
            query = ProgressLog.find()
            if user_id:
                query = query.find(ProgressLog.user.id == user_id)  # type: ignore
            if habit_id:
                query = query.find(ProgressLog.habit.id == habit_id)  # type: ignore
            if completed is not None:
                query = query.find(ProgressLog.completed == completed)

            count = await query.count()
            logger.debug(f"Total progress logs count: {count}")
            return count
        except Exception as e:
            logger.error(f"Error counting progress logs: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_current_streak(user_id: PydanticObjectId, habit_id: PydanticObjectId) -> int:
        """
        Get the current streak for a user's habit.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId

        Returns:
            Current streak count
        """
        try:
            latest_log = (
                await ProgressLog.find(
                    ProgressLog.user.id == user_id,  # type: ignore
                    ProgressLog.habit.id == habit_id,  # type: ignore
                )
                .sort(-ProgressLog.log_date)  # type: ignore
                .first_or_none()
            )

            streak = latest_log.streak if latest_log else 0
            logger.debug(f"Current streak for user {user_id}, habit {habit_id}: {streak}")
            return streak
        except Exception as e:
            logger.error(
                f"Error getting current streak for user {user_id}, habit {habit_id}: {e}",
                exc_info=True,
            )
            raise

    @staticmethod
    async def calculate_completion_rate(
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
        days: int = 30,
    ) -> float:
        """
        Calculate completion rate for a habit over specified days.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId
            days: Number of days to calculate over

        Returns:
            Completion rate as percentage (0-100)
        """
        try:
            cutoff_date = date.today() - timedelta(days=days)
            logs = await ProgressLog.find(
                ProgressLog.user.id == user_id,  # type: ignore
                ProgressLog.habit.id == habit_id,  # type: ignore
                ProgressLog.log_date >= cutoff_date,
            ).to_list()

            if not logs:
                return 0.0

            completed_count = sum(1 for log in logs if log.completed)
            rate = (completed_count / len(logs)) * 100
            logger.debug(
                f"Completion rate for user {user_id}, habit {habit_id} (last {days} days): {rate:.2f}%"
            )
            return rate
        except Exception as e:
            logger.error(
                f"Error calculating completion rate for user {user_id}, habit {habit_id}: {e}",
                exc_info=True,
            )
            raise
