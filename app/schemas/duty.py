"""Duty schemas."""

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field

from app.models.duty import DutyType, DutyStatus


class DutyRotationBase(BaseModel):
    """Base duty rotation schema."""
    duty_type: DutyType
    duty_date: date
    notes: Optional[str] = None


class DutyRotationCreate(DutyRotationBase):
    """Schema for creating duty rotation."""
    mess_id: int
    user_id: int


class DutyRotationUpdate(BaseModel):
    """Schema for updating duty rotation."""
    user_id: Optional[int] = None
    status: Optional[DutyStatus] = None
    notes: Optional[str] = None
    override_reason: Optional[str] = None


class DutyRotationResponse(DutyRotationBase):
    """Schema for duty rotation response."""
    id: int
    mess_id: int
    user_id: int
    user_name: Optional[str] = None
    status: DutyStatus
    is_overridden: bool
    override_reason: Optional[str]
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class DutyRotateRequest(BaseModel):
    """Schema for rotating duties."""
    duty_type: DutyType
    start_date: date
    end_date: date
