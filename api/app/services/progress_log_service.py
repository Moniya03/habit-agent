"""
Progress log service for managing progress tracking operations.
Follows repository pattern with clean separation of concerns.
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
    """Service class for ProgressLog CRUD operations using Beanie's built-in methods."""

    @staticmethod
    def _get_id_from_link(link) -> str:
        """Helper to extract ID from Beanie Link."""
        if hasattr(link, 'ref'):
            return str(link.ref.id)  # type: ignore
        return str(link.id)  # type: ignore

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

        Raises:
            ValueError: If user or habit not found, or if log already exists for this date
        """
        logger.info(f"Creating progress log: user_id={user_id}, habit_id={habit_id}, completed={completed}")

        user = await User.get(user_id)
        if not user:
            logger.error(f"User not found: {user_id}")
            raise ValueError(f"User not found: {user_id}")

        habit = await Habit.get(habit_id)
        if not habit:
            logger.error(f"Habit not found: {habit_id}")
            raise ValueError(f"Habit not found: {habit_id}")

        # Use today if no date provided
        target_date = log_date or date.today()

        # Check for existing log on the same date
        existing_log = await ProgressLog.find_one(
            ProgressLog.user.id == user_id,  # type: ignore
            ProgressLog.habit.id == habit_id,  # type: ignore
            ProgressLog.log_date == target_date,
        )

        if existing_log:
            logger.warning(
                f"Progress log already exists for user {user_id}, habit {habit_id}, date {target_date}. "
                f"Updating existing log {existing_log.id}"
            )
            # Update the existing log instead of creating a duplicate
            existing_log.completed = completed
            existing_log.streak = streak
            if sentiment is not None:
                existing_log.sentiment = sentiment
            if notes is not None:
                existing_log.notes = notes
            await existing_log.save()
            logger.info(f"Updated existing progress log {existing_log.id}")
            return existing_log

        try:
            from beanie import Link
            progress_log = ProgressLog(
                user=Link(user, User),  # type: ignore
                habit=Link(habit, Habit),  # type: ignore
                log_date=target_date,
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
            logger.error(f"Error inserting progress log: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_id(log_id: PydanticObjectId, fetch_links: bool = False) -> Optional[ProgressLog]:
        """
        Get progress log by ID using Beanie's get method.

        Args:
            log_id: ProgressLog's ObjectId
            fetch_links: Whether to fetch linked documents

        Returns:
            ProgressLog document or None if not found
        """
        if fetch_links:
            return await ProgressLog.get(log_id, fetch_links=True)
        return await ProgressLog.get(log_id)

    @staticmethod
    async def get_by_id_and_user(
        log_id: PydanticObjectId,
        user_id: PydanticObjectId
    ) -> Optional[ProgressLog]:
        """
        Get progress log by ID and verify it belongs to user.

        Args:
            log_id: ProgressLog's ObjectId
            user_id: User's ObjectId

        Returns:
            ProgressLog document or None if not found or doesn't belong to user
        """
        log = await ProgressLog.get(log_id)
        if not log:
            return None

        # Check ownership
        if str(log.user.ref.id if hasattr(log.user, 'ref') else log.user.id) != str(user_id):  # type: ignore
            return None

        return log

    @staticmethod
    async def get_by_user(
        user_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ProgressLog]:
        """
        Get all progress logs for a user using Beanie's find method.

        Args:
            user_id: User's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of ProgressLog documents
        """
        return await (
            ProgressLog.find(ProgressLog.user.id == user_id)  # type: ignore
            .sort(-ProgressLog.log_date)  # type: ignore
            .skip(skip)
            .limit(limit)
            .to_list()
        )

    @staticmethod
    async def get_by_habit(
        habit_id: PydanticObjectId,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ProgressLog]:
        """
        Get all progress logs for a habit using Beanie's find method.

        Args:
            habit_id: Habit's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of ProgressLog documents
        """
        return await (
            ProgressLog.find(ProgressLog.habit.id == habit_id)  # type: ignore
            .sort(-ProgressLog.log_date)  # type: ignore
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
    ) -> List[ProgressLog]:
        """
        Get progress logs for a specific user and habit using Beanie's find method.

        Args:
            user_id: User's ObjectId
            habit_id: Habit's ObjectId
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of ProgressLog documents
        """
        return await (
            ProgressLog.find(
                ProgressLog.user.id == user_id,  # type: ignore
                ProgressLog.habit.id == habit_id,  # type: ignore
            )
            .sort(-ProgressLog.log_date)  # type: ignore
            .skip(skip)
            .limit(limit)
            .to_list()
        )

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
        Get progress logs within a date range using Beanie's find method.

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
        query = ProgressLog.find(
            ProgressLog.log_date >= start_date,
            ProgressLog.log_date <= end_date,
        )

        if user_id:
            query = query.find(ProgressLog.user.id == user_id)  # type: ignore
        if habit_id:
            query = query.find(ProgressLog.habit.id == habit_id)  # type: ignore

        return await query.sort(-ProgressLog.log_date).skip(skip).limit(limit).to_list()  # type: ignore

    @staticmethod
    async def get_recent(
        user_id: Optional[PydanticObjectId] = None,
        habit_id: Optional[PydanticObjectId] = None,
        days: int = 7,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ProgressLog]:
        """
        Get recent progress logs within specified days using Beanie's find method.

        Args:
            user_id: User's ObjectId (optional)
            habit_id: Habit's ObjectId (optional)
            days: Number of days to look back
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of ProgressLog documents
        """
        cutoff_date = date.today() - timedelta(days=days)
        query = ProgressLog.find(ProgressLog.log_date >= cutoff_date)

        if user_id:
            query = query.find(ProgressLog.user.id == user_id)  # type: ignore
        if habit_id:
            query = query.find(ProgressLog.habit.id == habit_id)  # type: ignore

        return await query.sort(-ProgressLog.log_date).skip(skip).limit(limit).to_list()  # type: ignore

    @staticmethod
    async def update(log_id: PydanticObjectId, update_data: dict) -> Optional[ProgressLog]:
        """
        Update progress log fields using Beanie's save method.

        Args:
            log_id: ProgressLog's ObjectId
            update_data: Dictionary of fields to update

        Returns:
            Updated ProgressLog document or None if not found
        """
        log = await ProgressLog.get(log_id)
        if not log:
            return None

        # Update only provided fields
        for key, value in update_data.items():
            if hasattr(log, key) and key not in ['id', 'created_at', 'user', 'habit']:
                setattr(log, key, value)

        await log.save()
        logger.info(f"Updated progress log: {log_id}")
        return log

    @staticmethod
    async def update_for_user(
        log_id: PydanticObjectId,
        user_id: PydanticObjectId,
        update_data: dict
    ) -> Optional[ProgressLog]:
        """
        Update progress log after verifying ownership.

        Args:
            log_id: ProgressLog's ObjectId
            user_id: User's ObjectId
            update_data: Dictionary of fields to update

        Returns:
            Updated ProgressLog document or None if not found or doesn't belong to user
        """
        log = await ProgressLogService.get_by_id_and_user(log_id, user_id)
        if not log:
            return None

        # Update only provided fields
        for key, value in update_data.items():
            if hasattr(log, key) and key not in ['id', 'created_at', 'user', 'habit']:
                setattr(log, key, value)

        await log.save()
        logger.info(f"Updated progress log: {log_id} for user: {user_id}")
        return log

    @staticmethod
    async def delete(log_id: PydanticObjectId) -> bool:
        """
        Delete progress log by ID using Beanie's delete method.

        Args:
            log_id: ProgressLog's ObjectId

        Returns:
            True if deleted, False if not found
        """
        log = await ProgressLog.get(log_id)
        if not log:
            return False

        await log.delete()
        logger.info(f"Deleted progress log: {log_id}")
        return True

    @staticmethod
    async def delete_for_user(
        log_id: PydanticObjectId,
        user_id: PydanticObjectId
    ) -> bool:
        """
        Delete progress log after verifying ownership.

        Args:
            log_id: ProgressLog's ObjectId
            user_id: User's ObjectId

        Returns:
            True if deleted, False if not found or doesn't belong to user
        """
        log = await ProgressLogService.get_by_id_and_user(log_id, user_id)
        if not log:
            return False

        await log.delete()
        logger.info(f"Deleted progress log: {log_id} for user: {user_id}")
        return True

    @staticmethod
    async def count(
        user_id: Optional[PydanticObjectId] = None,
        habit_id: Optional[PydanticObjectId] = None,
        completed: Optional[bool] = None,
    ) -> int:
        """
        Get count of progress logs using Beanie's count method.

        Args:
            user_id: User's ObjectId (optional)
            habit_id: Habit's ObjectId (optional)
            completed: Completion status filter (optional)

        Returns:
            Total number of progress logs
        """
        query = ProgressLog.find()
        if user_id:
            query = query.find(ProgressLog.user.id == user_id)  # type: ignore
        if habit_id:
            query = query.find(ProgressLog.habit.id == habit_id)  # type: ignore
        if completed is not None:
            query = query.find(ProgressLog.completed == completed)

        return await query.count()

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
        latest_log = await (
            ProgressLog.find(
                ProgressLog.user.id == user_id,  # type: ignore
                ProgressLog.habit.id == habit_id,  # type: ignore
            )
            .sort(-ProgressLog.log_date)  # type: ignore
            .first_or_none()
        )

        return latest_log.streak if latest_log else 0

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
        cutoff_date = date.today() - timedelta(days=days)
        logs = await ProgressLog.find(
            ProgressLog.user.id == user_id,  # type: ignore
            ProgressLog.habit.id == habit_id,  # type: ignore
            ProgressLog.log_date >= cutoff_date,
        ).to_list()

        if not logs:
            return 0.0

        completed_count = sum(1 for log in logs if log.completed)
        return (completed_count / len(logs)) * 100

