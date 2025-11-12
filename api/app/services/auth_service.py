"""
Authentication service for handling user authentication, JWT tokens, and password management.
"""

from datetime import datetime, timedelta
from typing import Optional
import hashlib
import bcrypt
from jose import JWTError, jwt

from app.models.users import User
from app.config import settings
from app.exceptions import UnauthorizedException, BadRequestException


class AuthService:
    """Service for authentication operations."""

    @staticmethod
    def _prepare_password(password: str) -> bytes:
        """
        Prepare password for bcrypt by hashing with SHA-256 first.
        This ensures the password is always within bcrypt's 72-byte limit.
        """
        return hashlib.sha256(password.encode('utf-8')).digest()

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        prepared_password = AuthService._prepare_password(plain_password)
        return bcrypt.checkpw(prepared_password, hashed_password.encode('utf-8'))

    @staticmethod
    def get_password_hash(password: str) -> str:
        """Hash a password using SHA-256 + bcrypt for security and length handling."""
        prepared_password = AuthService._prepare_password(password)
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(prepared_password, salt)
        return hashed.decode('utf-8')

    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create a new access token."""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

        to_encode.update({"exp": expire, "type": "access"})
        encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
        return encoded_jwt

    @staticmethod
    def create_refresh_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create a new refresh token."""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
        return encoded_jwt

    @staticmethod
    def verify_token(token: str, token_type: str = "access") -> dict:
        """Verify and decode a token."""
        try:
            payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
            if payload.get("type") != token_type:
                raise UnauthorizedException("Invalid token type")
            return payload
        except JWTError:
            raise UnauthorizedException("Could not validate credentials")

    async def signup(self, username: str, email: str, password: str) -> User:
        """Register a new user."""
        # Check if username already exists
        existing_user = await User.find_one(User.username == username)
        if existing_user:
            raise BadRequestException("Username already registered")

        # Check if email already exists
        existing_email = await User.find_one(User.email == email)
        if existing_email:
            raise BadRequestException("Email already registered")

        # Create new user
        password_hash = self.get_password_hash(password)
        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        await user.insert()
        return user

    async def login(self, username: str, password: str) -> tuple[User, str, str]:
        """Authenticate a user and return tokens."""
        # Find user by username
        user = await User.find_one(User.username == username)
        if not user:
            raise UnauthorizedException("Incorrect username or password")

        # Verify password
        if not self.verify_password(password, user.password_hash):
            raise UnauthorizedException("Incorrect username or password")

        # Check if user is active
        if not user.is_active:
            raise UnauthorizedException("User account is disabled")

        # Create tokens
        access_token = self.create_access_token(data={"sub": str(user.id), "username": user.username})
        refresh_token = self.create_refresh_token(data={"sub": str(user.id)})

        # Store refresh token
        user.refresh_token = refresh_token
        user.refresh_token_expires = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        await user.save()

        return user, access_token, refresh_token

    async def refresh_access_token(self, refresh_token: str) -> str:
        """Generate a new access token from a refresh token."""
        # Verify refresh token
        payload = self.verify_token(refresh_token, token_type="refresh")
        user_id = payload.get("sub")

        if not user_id:
            raise UnauthorizedException("Invalid token")

        # Find user and verify refresh token
        user = await User.get(user_id)
        if not user:
            raise UnauthorizedException("User not found")

        if user.refresh_token != refresh_token:
            raise UnauthorizedException("Invalid refresh token")

        if user.refresh_token_expires and user.refresh_token_expires < datetime.utcnow():
            raise UnauthorizedException("Refresh token expired")

        # Create new access token
        access_token = self.create_access_token(data={"sub": str(user.id), "username": user.username})
        return access_token

    async def logout(self, user: User) -> None:
        """Logout a user by invalidating their refresh token."""
        user.refresh_token = None
        user.refresh_token_expires = None
        await user.save()

    async def get_current_user(self, token: str) -> User:
        """Get the current user from an access token."""
        payload = self.verify_token(token, token_type="access")
        user_id = payload.get("sub")

        if not user_id:
            raise UnauthorizedException("Could not validate credentials")

        user = await User.get(user_id)
        if not user:
            raise UnauthorizedException("User not found")

        if not user.is_active:
            raise UnauthorizedException("User account is disabled")

        return user
