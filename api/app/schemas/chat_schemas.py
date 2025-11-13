"""
Schemas for chat and LangGraph parsing endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional
from app.types.rl_context import RLContext


class ChatRequest(BaseModel):
    """Request schema for /chat endpoint."""
    message: str = Field(..., min_length=1, description="User's chat message")
    user_id: str = Field(..., description="User ID (MongoDB ObjectId as string)")
    habit_id: str = Field(..., description="Habit ID (MongoDB ObjectId as string)")


class ChatResponse(BaseModel):
    """Response schema for /chat endpoint with parsed context."""
    parsed_context: RLContext = Field(..., description="Structured context extracted from message")


class RecommendRequest(BaseModel):
    """Request schema for /recommend endpoint."""
    user_id: str = Field(..., description="User ID")
    habit_id: str = Field(..., description="Habit ID")
    context: RLContext = Field(..., description="Parsed context from LangGraph")


class RecommendResponse(BaseModel):
    """Response schema for /recommend endpoint with RL action."""
    action: str = Field(..., description="Selected action by RL agent")
    message: str = Field(..., description="Generated message for the user")
    interaction_id: Optional[str] = Field(None, description="Stored interaction ID")
