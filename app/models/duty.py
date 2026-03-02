"""Duty rotation model."""

from datetime import datetime, date
from sqlalchemy import Boolean, Column, Date, DateTime, Integer, String, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class DutyType(str, enum.Enum):
    """Duty type enumeration."""
    COOKING = "cooking"
    CLEANING = "cleaning"
    SHOPPING = "shopping"
    MANAGER = "manager"


class DutyStatus(str, enum.Enum):
    """Duty status enumeration."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SKIPPED = "skipped"


class DutyRotation(Base):
    """Duty rotation model for managing member duties."""

    __tablename__ = "duty_rotations"

    id = Column(Integer, primary_key=True, index=True)
    mess_id = Column(Integer, ForeignKey("messes.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Duty details
    duty_type = Column(Enum(DutyType), nullable=False)
    duty_date = Column(Date, nullable=False, index=True, default=date.today)
    status = Column(Enum(DutyStatus), default=DutyStatus.PENDING, nullable=False)
    
    # Override tracking
    is_overridden = Column(Boolean, default=False, nullable=False)
    overridden_by_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    override_reason = Column(String(500), nullable=True)
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    mess = relationship("Mess", back_populates="duty_rotations")
    user = relationship("User", back_populates="duty_assignments", foreign_keys=[user_id])

    def __repr__(self):
        return f"<DutyRotation(id={self.id}, user_id={self.user_id}, type={self.duty_type}, date={self.duty_date})>"
