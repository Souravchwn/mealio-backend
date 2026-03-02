"""Mess and MessMember models."""

from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base


class Mess(Base):
    """Mess model for managing shared living spaces."""

    __tablename__ = "messes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    address = Column(Text, nullable=True)
    
    # Mess settings
    invite_code = Column(String(50), unique=True, index=True, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    max_members = Column(Integer, default=20, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    members = relationship("MessMember", back_populates="mess", cascade="all, delete-orphan")
    meal_attendances = relationship("MealAttendance", back_populates="mess", cascade="all, delete-orphan")
    expenses = relationship("Expense", back_populates="mess", cascade="all, delete-orphan")
    duty_rotations = relationship("DutyRotation", back_populates="mess", cascade="all, delete-orphan")
    inventory_items = relationship("Inventory", back_populates="mess", cascade="all, delete-orphan")
    webhooks = relationship("Webhook", back_populates="mess", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Mess(id={self.id}, name='{self.name}')>"


class MessMember(Base):
    """MessMember model for user membership in a mess."""

    __tablename__ = "mess_members"
    __table_args__ = (
        UniqueConstraint('mess_id', 'user_id', name='uq_mess_user'),
    )

    id = Column(Integer, primary_key=True, index=True)
    mess_id = Column(Integer, ForeignKey("messes.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Role and status
    is_admin = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Joining information
    joined_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    left_at = Column(DateTime, nullable=True)
    
    # Relationships
    mess = relationship("Mess", back_populates="members")
    user = relationship("User", back_populates="mess_memberships")

    def __repr__(self):
        return f"<MessMember(id={self.id}, mess_id={self.mess_id}, user_id={self.user_id}, is_admin={self.is_admin})>"
