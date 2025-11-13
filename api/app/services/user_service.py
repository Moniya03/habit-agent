"""
User service for managing user operations.
Follows repository pattern with clean separation of concerns.
"""

from typing import List, Optional
from beanie import PydanticObjectId
from datetime import datetime

from app.models.users import User
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class UserService:
    """Service class for User CRUD operations using Beanie's built-in methods."""

    @staticmethod
    async def create(username: str, email: str, password_hash: str = "") -> User:
        """
        Create a new user.

        Args:
            username: User's username
            email: User's email
            password_hash: Hashed password

        Returns:
            Created User document
        """
        user = User(
            username=username,
            email=email,
            password_hash=password_hash
        )
        await user.insert()
        logger.info(f"Created user: {user.username} (ID: {user.id})")
        return user

    @staticmethod
    async def get_by_id(user_id: PydanticObjectId) -> Optional[User]:
        """
        Get user by ID using Beanie's get method.

        Args:
            user_id: User's ObjectId

        Returns:
            User document or None if not found
        """
        return await User.get(user_id)

    @staticmethod
    async def get_by_username(username: str) -> Optional[User]:
        """
        Get user by username using Beanie's find_one method.

        Args:
            username: User's username

        Returns:
            User document or None if not found
        """
        return await User.find_one(User.username == username)

    @staticmethod
    async def get_by_email(email: str) -> Optional[User]:
        """
        Get user by email using Beanie's find_one method.

        Args:
            email: User's email

        Returns:
            User document or None if not found
        """
        return await User.find_one(User.email == email)

    @staticmethod
    async def get_all(skip: int = 0, limit: int = 100) -> List[User]:
        """
        Get all users with pagination using Beanie's find method.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of User documents
        """
        return await User.find_all().skip(skip).limit(limit).to_list()

    @staticmethod
    async def update(user_id: PydanticObjectId, update_data: dict) -> Optional[User]:
        """
        Update user fields using Beanie's update method.

        Args:
            user_id: User's ObjectId
            update_data: Dictionary of fields to update

        Returns:
            Updated User document or None if not found
        """
        user = await User.get(user_id)
        if not user:
            return None

        # Update only provided fields
        user.updated_at = datetime.utcnow()
        for key, value in update_data.items():
            if hasattr(user, key) and key not in ['id', 'created_at']:
                setattr(user, key, value)

        await user.save()
        logger.info(f"Updated user: {user_id}")
        return user

    @staticmethod
    async def delete(user_id: PydanticObjectId) -> bool:
        """
        Delete user by ID using Beanie's delete method.

        Args:
            user_id: User's ObjectId

        Returns:
            True if deleted, False if not found
        """
        user = await User.get(user_id)
        if not user:
            return False

        await user.delete()
        logger.info(f"Deleted user: {user_id}")
        return True

    @staticmethod
    async def count() -> int:
        """
        Get total count of users using Beanie's count method.

        Returns:
            Total number of users
        """
        return await User.count()
