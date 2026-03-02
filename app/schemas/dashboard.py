"""Dashboard schemas."""

from datetime import date
from typing import List, Dict, Any
from pydantic import BaseModel

from app.schemas.meal import MealSummary, UserMealSummary
from app.schemas.expense import ExpenseSummary, UserBalanceResponse
from app.schemas.duty import DutyRotationResponse
from app.schemas.inventory import InventoryResponse


from decimal import Decimal

class DashboardSummary(BaseModel):
    """Schema for dashboard summary."""
    mess_id: int
    mess_name: str
    total_members: int
    
    # Meal summary
    today_meals: MealSummary
    this_month_meals: int
    
    # Expense summary
    this_month_expenses: Decimal
    meal_rate: Decimal
    user_balance: UserBalanceResponse
    
    # Duty summary
    upcoming_duties: List[DutyRotationResponse]
    
    # Inventory alerts
    low_stock_items: List[InventoryResponse]


class CalendarData(BaseModel):
    """Schema for calendar data."""
    year: int
    month: int
    days: List[Dict[str, Any]]


class DashboardCalendar(BaseModel):
    """Schema for dashboard calendar."""
    mess_id: int
    user_id: int
    calendar: CalendarData
