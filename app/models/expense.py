"""Expense model."""

from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, String, Numeric, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class ExpenseCategory(str, enum.Enum):
    """Expense category enumeration."""
    GROCERIES = "groceries"
    VEGETABLES = "vegetables"
    MEAT_FISH = "meat_fish"
    UTILITIES = "utilities"
    CLEANING = "cleaning"
    OTHER = "other"


class Expense(Base):
    """Expense model for tracking mess expenses."""

    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    mess_id = Column(Integer, ForeignKey("messes.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Expense details
    amount = Column(Numeric(12, 2), nullable=False)
    category = Column(Enum(ExpenseCategory), nullable=False, index=True)
    description = Column(Text, nullable=False)
    
    # Optional fields
    receipt_url = Column(String(500), nullable=True)
    notes = Column(Text, nullable=True)
    
    # Date tracking
    expense_date = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    mess = relationship("Mess", back_populates="expenses")
    user = relationship("User", back_populates="expenses")

    def __repr__(self):
        return f"<Expense(id={self.id}, amount={self.amount}, category={self.category})>"
