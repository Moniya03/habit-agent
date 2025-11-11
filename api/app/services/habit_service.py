"""
Habit service for managing habit operations.
"""

from typing import List, Optional
from beanie import PydanticObjectId
from datetime import datetime

from app.models.habits import Habit
from app.models.users import User
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class HabitService:
    """Service class for Habit CRUD operations."""

    @staticmethod
    async def create(
        user_id: PydanticObjectId,
        name: str,
        goal: Optional[str] = None,
        time_preference: Optional[str] = None,
        category: Optional[str] = None,
        is_active: bool = True,
    ) -> Habit:
        """
        Create a new habit.

        Args:
            user_id: User's ObjectId
            name: Habit name
            goal: Goal description (optional)
            time_preference: Preferred time (optional)
            category: Habit category (optional)
            is_active: Whether habit is active (default: True)

        Returns:
            Created Habit document
        """
        try:
            user = await User.get(user_id)
            if not user:
                raise ValueError(f"User not found: {user_id}")

            habit = Habit(
                user=user,  # type: ignore
                name=name,
                goal=goal,
                time_preference=time_preference,
                category=category,
                is_active=is_active,
            )
            await habit.insert()
            logger.info(f"Created habit: {habit.name} for user {user_id} (ID: {habit.id})")
            return habit
        except Exception as e:
            logger.error(f"Error creating habit {name} for user {user_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_id(habit_id: PydanticObjectId, fetch_links: bool = False) -> Optional[Habit]:
        """
        Get habit by ID.

        Args:
            habit_id: Habit's ObjectId
            fetch_links: Whether to fetch linked documents

        Returns:
            Habit document or None if not found
        """
        try:
            if fetch_links:
                habit = await Habit.get(habit_id, fetch_links=True)
            else:
                habit = await Habit.get(habit_id)

            if habit:
                logger.debug(f"Retrieved habit by ID: {habit_id}")
            else:
                logger.warning(f"Habit not found: {habit_id}")
            return habit
        except Exception as e:
            logger.error(f"Error getting habit {habit_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_user(
        user_id: PydanticObjectId,
        is_active: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Habit]:
        """
        Get all habits for a user.

        Args:
            user_id: User's ObjectId
            is_active: Filter by active status (optional)
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Habit documents
        """
        try:
            query = Habit.find(Habit.user.id == user_id)  # type: ignore
            if is_active is not None:
                query = query.find(Habit.is_active == is_active)

            habits = await query.skip(skip).limit(limit).to_list()
            logger.debug(f"Retrieved {len(habits)} habits for user {user_id}")
            return habits
        except Exception as e:
            logger.error(f"Error getting habits for user {user_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_category(
        category: str,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Habit]:
        """
        Get habits by category.

        Args:
            category: Habit category
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Habit documents
        """
        try:
            habits = await Habit.find(Habit.category == category).skip(skip).limit(limit).to_list()
            logger.debug(f"Retrieved {len(habits)} habits for category {category}")
            return habits
        except Exception as e:
            logger.error(f"Error getting habits by category {category}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_all(skip: int = 0, limit: int = 100) -> List[Habit]:
        """
        Get all habits with pagination.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Habit documents
        """
        try:
            habits = await Habit.find_all().skip(skip).limit(limit).to_list()
            logger.debug(f"Retrieved {len(habits)} habits (skip={skip}, limit={limit})")
            return habits
        except Exception as e:
            logger.error(f"Error getting all habits: {e}", exc_info=True)
            raise

    @staticmethod
    async def update(habit_id: PydanticObjectId, **kwargs) -> Optional[Habit]:
        """
        Update habit fields.

        Args:
            habit_id: Habit's ObjectId
            **kwargs: Fields to update

        Returns:
            Updated Habit document or None if not found
        """
        try:
            habit = await Habit.get(habit_id)
            if not habit:
                logger.warning(f"Habit not found for update: {habit_id}")
                return None

            for key, value in kwargs.items():
                if hasattr(habit, key):
                    setattr(habit, key, value)

            await habit.save()
            logger.info(f"Updated habit: {habit_id}")
            return habit
        except Exception as e:
            logger.error(f"Error updating habit {habit_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def deactivate(habit_id: PydanticObjectId) -> Optional[Habit]:
        """
        Deactivate a habit.

        Args:
            habit_id: Habit's ObjectId

        Returns:
            Updated Habit document or None if not found
        """
        try:
            return await HabitService.update(habit_id, is_active=False)
        except Exception as e:
            logger.error(f"Error deactivating habit {habit_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def activate(habit_id: PydanticObjectId) -> Optional[Habit]:
        """
        Activate a habit.

        Args:
            habit_id: Habit's ObjectId

        Returns:
            Updated Habit document or None if not found
        """
        try:
            return await HabitService.update(habit_id, is_active=True)
        except Exception as e:
            logger.error(f"Error activating habit {habit_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def delete(habit_id: PydanticObjectId) -> bool:
        """
        Delete habit by ID.

        Args:
            habit_id: Habit's ObjectId

        Returns:
            True if deleted, False if not found
        """
        try:
            habit = await Habit.get(habit_id)
            if not habit:
                logger.warning(f"Habit not found for deletion: {habit_id}")
                return False

            await habit.delete()
            logger.info(f"Deleted habit: {habit_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting habit {habit_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def count(user_id: Optional[PydanticObjectId] = None) -> int:
        """
        Get count of habits, optionally filtered by user.

        Args:
            user_id: User's ObjectId (optional)

        Returns:
            Total number of habits
        """
        try:
            if user_id:
                count = await Habit.find(Habit.user.id == user_id).count()  # type: ignore
            else:
                count = await Habit.count()
            logger.debug(f"Total habits count: {count}")
            return count
        except Exception as e:
            logger.error(f"Error counting habits: {e}", exc_info=True)
            raise
