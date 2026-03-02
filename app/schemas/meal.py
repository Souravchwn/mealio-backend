"""Meal schemas."""

from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel

from app.models.meal import MealType


class MealAttendanceBase(BaseModel):
    """Base meal attendance schema."""
    meal_date: date
    meal_type: MealType
    is_attending: bool = True


class MealAttendanceCreate(MealAttendanceBase):
    """Schema for creating meal attendance."""
    mess_id: int


class MealAttendanceUpdate(BaseModel):
    """Schema for updating meal attendance."""
    is_attending: bool
    override_reason: Optional[str] = None


class MealAttendanceResponse(MealAttendanceBase):
    """Schema for meal attendance response."""
    id: int
    mess_id: int
    user_id: int
    is_overridden: bool
    override_reason: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MealSummary(BaseModel):
    """Schema for meal summary."""
    date: date
    breakfast: int = 0
    lunch: int = 0
    dinner: int = 0
    total: int = 0


class UserMealSummary(BaseModel):
    """Schema for user meal summary."""
    user_id: int
    user_name: str
    breakfast_count: int = 0
    lunch_count: int = 0
    dinner_count: int = 0
    total_meals: int = 0


from decimal import Decimal

class MealRateResponse(BaseModel):
    """Schema for meal rate response."""
    mess_id: int
    start_date: date
    end_date: date
    total_expenses: Decimal
    total_meals: int
    meal_rate: Decimal
