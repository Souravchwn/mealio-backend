"""Webhook model."""

from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class WebhookType(str, enum.Enum):
    """Webhook type enumeration."""
    TELEGRAM = "telegram"
    DISCORD = "discord"


class WebhookEvent(str, enum.Enum):
    """Webhook event enumeration."""
    MEMBER_JOINED = "member_joined"
    MEMBER_LEFT = "member_left"
    EXPENSE_ADDED = "expense_added"
    DUTY_ASSIGNED = "duty_assigned"
    LOW_STOCK = "low_stock"
    MEAL_REMINDER = "meal_reminder"


class Webhook(Base):
    """Webhook model for notifications."""

    __tablename__ = "webhooks"

    id = Column(Integer, primary_key=True, index=True)
    mess_id = Column(Integer, ForeignKey("messes.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Webhook details
    webhook_type = Column(Enum(WebhookType), nullable=False)
    webhook_url = Column(String(500), nullable=False)
    webhook_token = Column(String(500), nullable=True)  # For Telegram bot token
    chat_id = Column(String(100), nullable=True)  # For Telegram chat ID
    
    # Event subscriptions
    enabled_events = Column(Text, nullable=False)  # JSON array of WebhookEvent values
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    last_triggered = Column(DateTime, nullable=True)
    failure_count = Column(Integer, default=0, nullable=False)
    last_error = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    mess = relationship("Mess", back_populates="webhooks")

    def __repr__(self):
        return f"<Webhook(id={self.id}, type={self.webhook_type}, active={self.is_active})>"
