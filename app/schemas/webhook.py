"""Webhook schemas."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

from app.models.webhook import WebhookType, WebhookEvent


class WebhookBase(BaseModel):
    """Base webhook schema."""
    webhook_type: WebhookType
    webhook_url: str = Field(..., max_length=500)
    webhook_token: Optional[str] = Field(None, max_length=500)
    chat_id: Optional[str] = Field(None, max_length=100)
    enabled_events: List[WebhookEvent]


class WebhookCreate(WebhookBase):
    """Schema for creating webhook."""
    mess_id: int


class WebhookUpdate(BaseModel):
    """Schema for updating webhook."""
    webhook_url: Optional[str] = Field(None, max_length=500)
    webhook_token: Optional[str] = Field(None, max_length=500)
    chat_id: Optional[str] = Field(None, max_length=100)
    enabled_events: Optional[List[WebhookEvent]] = None
    is_active: Optional[bool] = None


class WebhookResponse(WebhookBase):
    """Schema for webhook response."""
    id: int
    mess_id: int
    is_active: bool
    last_triggered: Optional[datetime]
    failure_count: int
    last_error: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
