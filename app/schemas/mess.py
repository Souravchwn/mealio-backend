"""Mess schemas."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr

from app.schemas.user import UserResponse


class MessBase(BaseModel):
    """Base mess schema."""
    name: str = Field(..., min_length=2, max_length=255)
    description: Optional[str] = None
    address: Optional[str] = None
    max_members: int = Field(20, ge=2, le=100)


class MessCreate(MessBase):
    """Schema for creating a mess."""
    pass


class MessUpdate(BaseModel):
    """Schema for updating a mess."""
    name: Optional[str] = Field(None, min_length=2, max_length=255)
    description: Optional[str] = None
    address: Optional[str] = None
    max_members: Optional[int] = Field(None, ge=2, le=100)
    is_active: Optional[bool] = None


class MessMemberResponse(BaseModel):
    """Schema for mess member response."""
    id: int
    user_id: int
    is_admin: bool
    is_active: bool
    joined_at: datetime
    user: UserResponse

    class Config:
        from_attributes = True


class MessResponse(MessBase):
    """Schema for mess response."""
    id: int
    invite_code: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    member_count: Optional[int] = None

    class Config:
        from_attributes = True


class MessDetailResponse(MessResponse):
    """Schema for detailed mess response with members."""
    members: List[MessMemberResponse] = []

    class Config:
        from_attributes = True


class JoinMessRequest(BaseModel):
    """Schema for joining a mess."""
    invite_code: str = Field(..., min_length=1, max_length=50)


class AddMemberRequest(BaseModel):
    """Schema for adding a member to mess."""
    user_email: EmailStr
    is_admin: bool = False


class UpdateMemberRequest(BaseModel):
    """Schema for updating member role."""
    is_admin: Optional[bool] = None
    is_active: Optional[bool] = None
