"""
Request and response schemas for User endpoints.
"""

from typing import Optional
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from beanie import PydanticObjectId


class UserCreateRequest(BaseModel):
    """Request schema for creating a user."""

    username: str = Field(..., min_length=3, max_length=50, description="Username")
    email: EmailStr = Field(..., description="User email address")

    class Config:
        json_schema_extra = {
            "example": {
                "username": "johndoe",
                "email": "john@example.com"
            }
        }


class UserUpdateRequest(BaseModel):
    """Request schema for updating a user."""

    username: Optional[str] = Field(None, min_length=3, max_length=50, description="Username")
    email: Optional[EmailStr] = Field(None, description="User email address")

    class Config:
        json_schema_extra = {
            "example": {
                "username": "johndoe_updated",
                "email": "john_new@example.com"
            }
        }


class UserResponse(BaseModel):
    """Response schema for user data."""

    id: str = Field(..., description="User ID")
    username: str = Field(..., description="Username")
    email: Optional[str] = Field(None, description="User email")
    created_at: datetime = Field(..., description="Account creation timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439011",
                "username": "johndoe",
                "email": "john@example.com",
                "created_at": "2025-11-11T10:00:00Z"
            }
        }


class UserSummaryResponse(BaseModel):
    """Response schema for user profile with summary."""

    id: str = Field(..., description="User ID")
    username: str = Field(..., description="Username")
    email: Optional[str] = Field(None, description="User email")
    created_at: datetime = Field(..., description="Account creation timestamp")
    total_habits: int = Field(..., description="Total number of habits")
    active_habits: int = Field(..., description="Number of active habits")
    total_logs: int = Field(..., description="Total progress logs")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439011",
                "username": "johndoe",
                "email": "john@example.com",
                "created_at": "2025-11-11T10:00:00Z",
                "total_habits": 5,
                "active_habits": 3,
                "total_logs": 45
            }
        }
