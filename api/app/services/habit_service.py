"""
Habit service for managing habit operations.
Follows repository pattern with clean separation of concerns.
"""

from typing import List, Optional, Dict, Any
from beanie import PydanticObjectId

from app.models.habits import Habit
from app.models.users import User
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class HabitService:
    """Service class for Habit CRUD operations using Beanie's built-in methods."""

    @staticmethod
    def _get_user_id_from_link(link) -> str:
        """Helper to extract user ID from Beanie Link."""
        if hasattr(link, 'ref'):
            return str(link.ref.id)  # type: ignore
        return str(link.id)  # type: ignore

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

        Raises:
            ValueError: If user not found
        """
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

    @staticmethod
    async def get_by_id(habit_id: PydanticObjectId, fetch_links: bool = False) -> Optional[Habit]:
        """
        Get habit by ID using Beanie's get method.

        Args:
            habit_id: Habit's ObjectId
            fetch_links: Whether to fetch linked documents

        Returns:
            Habit document or None if not found
        """
        if fetch_links:
            return await Habit.get(habit_id, fetch_links=True)
        return await Habit.get(habit_id)

    @staticmethod
    async def get_by_id_and_user(habit_id: PydanticObjectId, user_id: PydanticObjectId) -> Optional[Habit]:
        """
        Get habit by ID and verify it belongs to user.

        Args:
            habit_id: Habit's ObjectId
            user_id: User's ObjectId

        Returns:
            Habit document or None if not found or doesn't belong to user
        """
        habit = await Habit.get(habit_id)
        if not habit:
            return None

        # Check ownership
        if str(habit.user.ref.id if hasattr(habit.user, 'ref') else habit.user.id) != str(user_id):  # type: ignore
            return None

        return habit

    @staticmethod
    async def get_by_user(
        user_id: PydanticObjectId,
        is_active: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Habit]:
        """
        Get all habits for a user using Beanie's find method.

        Args:
            user_id: User's ObjectId
            is_active: Filter by active status (optional)
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Habit documents
        """
        query = Habit.find(Habit.user.id == user_id)  # type: ignore
        if is_active is not None:
            query = query.find(Habit.is_active == is_active)

        return await query.skip(skip).limit(limit).to_list()

    @staticmethod
    async def get_by_category(
        category: str,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Habit]:
        """
        Get habits by category using Beanie's find method.

        Args:
            category: Habit category
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Habit documents
        """
        return await Habit.find(Habit.category == category).skip(skip).limit(limit).to_list()

    @staticmethod
    async def get_all(skip: int = 0, limit: int = 100) -> List[Habit]:
        """
        Get all habits with pagination using Beanie's find_all method.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Habit documents
        """
        return await Habit.find_all().skip(skip).limit(limit).to_list()

    @staticmethod
    async def update(habit_id: PydanticObjectId, update_data: dict) -> Optional[Habit]:
        """
        Update habit fields using Beanie's save method.

        Args:
            habit_id: Habit's ObjectId
            update_data: Dictionary of fields to update

        Returns:
            Updated Habit document or None if not found
        """
        habit = await Habit.get(habit_id)
        if not habit:
            return None

        # Update only provided fields
        for key, value in update_data.items():
            if hasattr(habit, key) and key not in ['id', 'created_at', 'user']:
                setattr(habit, key, value)

        await habit.save()
        logger.info(f"Updated habit: {habit_id}")
        return habit

    @staticmethod
    async def update_for_user(
        habit_id: PydanticObjectId,
        user_id: PydanticObjectId,
        update_data: dict
    ) -> Optional[Habit]:
        """
        Update habit fields after verifying ownership.

        Args:
            habit_id: Habit's ObjectId
            user_id: User's ObjectId
            update_data: Dictionary of fields to update

        Returns:
            Updated Habit document or None if not found or doesn't belong to user
        """
        habit = await HabitService.get_by_id_and_user(habit_id, user_id)
        if not habit:
            return None

        # Update only provided fields
        for key, value in update_data.items():
            if hasattr(habit, key) and key not in ['id', 'created_at', 'user']:
                setattr(habit, key, value)

        await habit.save()
        logger.info(f"Updated habit: {habit_id} for user: {user_id}")
        return habit

    @staticmethod
    async def delete(habit_id: PydanticObjectId) -> bool:
        """
        Delete habit by ID using Beanie's delete method.

        Args:
            habit_id: Habit's ObjectId

        Returns:
            True if deleted, False if not found
        """
        habit = await Habit.get(habit_id)
        if not habit:
            return False

        await habit.delete()
        logger.info(f"Deleted habit: {habit_id}")
        return True

    @staticmethod
    async def delete_for_user(habit_id: PydanticObjectId, user_id: PydanticObjectId) -> bool:
        """
        Delete habit after verifying ownership.

        Args:
            habit_id: Habit's ObjectId
            user_id: User's ObjectId

        Returns:
            True if deleted, False if not found or doesn't belong to user
        """
        habit = await HabitService.get_by_id_and_user(habit_id, user_id)
        if not habit:
            return False

        await habit.delete()
        logger.info(f"Deleted habit: {habit_id} for user: {user_id}")
        return True

    @staticmethod
    async def count(user_id: Optional[PydanticObjectId] = None) -> int:
        """
        Get count of habits using Beanie's count method.

        Args:
            user_id: User's ObjectId (optional filter)

        Returns:
            Total number of habits
        """
        if user_id:
            return await Habit.find(Habit.user.id == user_id).count()  # type: ignore
        return await Habit.count()
