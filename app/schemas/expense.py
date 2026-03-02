"""Expense schemas."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

from app.models.expense import ExpenseCategory


class ExpenseBase(BaseModel):
    """Base expense schema."""
    amount: float = Field(..., gt=0)
    category: ExpenseCategory
    description: str = Field(..., min_length=1, max_length=500)
    notes: Optional[str] = None


class ExpenseCreate(ExpenseBase):
    """Schema for creating an expense."""
    mess_id: int
    expense_date: Optional[datetime] = None


class ExpenseUpdate(BaseModel):
    """Schema for updating an expense."""
    amount: Optional[float] = Field(None, gt=0)
    category: Optional[ExpenseCategory] = None
    description: Optional[str] = Field(None, min_length=1, max_length=500)
    notes: Optional[str] = None


class ExpenseResponse(ExpenseBase):
    """Schema for expense response."""
    id: int
    mess_id: int
    user_id: int
    user_name: Optional[str] = None
    receipt_url: Optional[str]
    expense_date: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ExpenseSummary(BaseModel):
    """Schema for expense summary."""
    total_expenses: float
    expense_by_category: dict
    expense_by_user: List[dict]


class UserBalanceResponse(BaseModel):
    """Schema for user balance response."""
    user_id: int
    user_name: str
    user_expenses: float
    user_meals: int
    meal_rate: float
    user_cost: float
    balance: float
    status: str  # credit, debit, settled
