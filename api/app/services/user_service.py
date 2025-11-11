"""
User service for managing user operations.
"""

from typing import List, Optional
from beanie import PydanticObjectId
from datetime import datetime

from app.models.users import User
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class UserService:
    """Service class for User CRUD operations."""

    @staticmethod
    async def create(username: str, email: Optional[str] = None) -> User:
        """
        Create a new user.

        Args:
            username: User's username
            email: User's email (optional)

        Returns:
            Created User document
        """
        try:
            user = User(username=username, email=email)
            await user.insert()
            logger.info(f"Created user: {user.username} (ID: {user.id})")
            return user
        except Exception as e:
            logger.error(f"Error creating user {username}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_id(user_id: PydanticObjectId) -> Optional[User]:
        """
        Get user by ID.

        Args:
            user_id: User's ObjectId

        Returns:
            User document or None if not found
        """
        try:
            user = await User.get(user_id)
            if user:
                logger.debug(f"Retrieved user by ID: {user_id}")
            else:
                logger.warning(f"User not found: {user_id}")
            return user
        except Exception as e:
            logger.error(f"Error getting user {user_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_username(username: str) -> Optional[User]:
        """
        Get user by username.

        Args:
            username: User's username

        Returns:
            User document or None if not found
        """
        try:
            user = await User.find_one(User.username == username)
            if user:
                logger.debug(f"Retrieved user by username: {username}")
            else:
                logger.warning(f"User not found with username: {username}")
            return user
        except Exception as e:
            logger.error(f"Error getting user by username {username}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_by_email(email: str) -> Optional[User]:
        """
        Get user by email.

        Args:
            email: User's email

        Returns:
            User document or None if not found
        """
        try:
            user = await User.find_one(User.email == email)
            if user:
                logger.debug(f"Retrieved user by email: {email}")
            else:
                logger.warning(f"User not found with email: {email}")
            return user
        except Exception as e:
            logger.error(f"Error getting user by email {email}: {e}", exc_info=True)
            raise

    @staticmethod
    async def get_all(skip: int = 0, limit: int = 100) -> List[User]:
        """
        Get all users with pagination.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of User documents
        """
        try:
            users = await User.find_all().skip(skip).limit(limit).to_list()
            logger.debug(f"Retrieved {len(users)} users (skip={skip}, limit={limit})")
            return users
        except Exception as e:
            logger.error(f"Error getting all users: {e}", exc_info=True)
            raise

    @staticmethod
    async def update(user_id: PydanticObjectId, **kwargs) -> Optional[User]:
        """
        Update user fields.

        Args:
            user_id: User's ObjectId
            **kwargs: Fields to update

        Returns:
            Updated User document or None if not found
        """
        try:
            user = await User.get(user_id)
            if not user:
                logger.warning(f"User not found for update: {user_id}")
                return None

            for key, value in kwargs.items():
                if hasattr(user, key):
                    setattr(user, key, value)

            await user.save()
            logger.info(f"Updated user: {user_id}")
            return user
        except Exception as e:
            logger.error(f"Error updating user {user_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def delete(user_id: PydanticObjectId) -> bool:
        """
        Delete user by ID.

        Args:
            user_id: User's ObjectId

        Returns:
            True if deleted, False if not found
        """
        try:
            user = await User.get(user_id)
            if not user:
                logger.warning(f"User not found for deletion: {user_id}")
                return False

            await user.delete()
            logger.info(f"Deleted user: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting user {user_id}: {e}", exc_info=True)
            raise

    @staticmethod
    async def count() -> int:
        """
        Get total count of users.

        Returns:
            Total number of users
        """
        try:
            count = await User.count()
            logger.debug(f"Total users count: {count}")
            return count
        except Exception as e:
            logger.error(f"Error counting users: {e}", exc_info=True)
            raise
