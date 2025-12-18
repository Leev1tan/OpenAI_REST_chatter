"""Pydantic schemas for request/response validation."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# ============ Request Schemas ============

class SessionCreate(BaseModel):
    """Schema for creating a new chat session."""
    title: Optional[str] = None
    model: Optional[str] = Field(default="gpt-4o-mini", description="OpenAI model to use")
    system_prompt: Optional[str] = Field(
        default=None,
        description="Optional system prompt to set context"
    )


class MessageCreate(BaseModel):
    """Schema for sending a new message."""
    content: str = Field(..., min_length=1, description="Message content")


# ============ Response Schemas ============

class MessageResponse(BaseModel):
    """Schema for a message in responses."""
    id: str
    role: str
    content: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost: float = 0.0
    created_at: datetime
    
    class Config:
        from_attributes = True


class SessionResponse(BaseModel):
    """Schema for session in list responses."""
    id: str
    title: Optional[str]
    model: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0
    total_tokens: int = 0
    total_cost: float = 0.0
    
    class Config:
        from_attributes = True


class SessionDetailResponse(BaseModel):
    """Schema for detailed session response with messages."""
    id: str
    title: Optional[str]
    model: str
    created_at: datetime
    updated_at: datetime
    messages: List[MessageResponse] = []
    total_tokens: int = 0
    total_cost: float = 0.0
    
    class Config:
        from_attributes = True


class ChatResponse(BaseModel):
    """Schema for chat completion response."""
    message: MessageResponse
    session_total_tokens: int
    session_total_cost: float


class ErrorResponse(BaseModel):
    """Schema for error responses."""
    detail: str
