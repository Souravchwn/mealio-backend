"""Meal attendance model."""

from datetime import datetime, date
from sqlalchemy import Boolean, Column, Date, DateTime, Integer, String, ForeignKey, Enum, UniqueConstraint
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class MealType(str, enum.Enum):
    """Meal type enumeration."""
    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"


class MealAttendance(Base):
    """Meal attendance model for tracking user meals."""

    __tablename__ = "meal_attendances"
    __table_args__ = (
        UniqueConstraint('mess_id', 'user_id', 'meal_date', 'meal_type', name='uq_mess_user_date_type'),
    )

    id = Column(Integer, primary_key=True, index=True)
    mess_id = Column(Integer, ForeignKey("messes.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Meal details
    meal_date = Column(Date, nullable=False, index=True, default=date.today)
    meal_type = Column(Enum(MealType), nullable=False, index=True)
    is_attending = Column(Boolean, default=True, nullable=False)
    
    # Override tracking
    is_overridden = Column(Boolean, default=False, nullable=False)
    overridden_by_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    override_reason = Column(String(500), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    mess = relationship("Mess", back_populates="meal_attendances")
    user = relationship("User", back_populates="meal_attendances", foreign_keys=[user_id])

    def __repr__(self):
        return f"<MealAttendance(id={self.id}, user_id={self.user_id}, date={self.meal_date}, type={self.meal_type})>"
