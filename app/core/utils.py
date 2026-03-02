"""Utility functions."""

from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from app.models.meal import MealAttendance
from app.models.expense import Expense


def calculate_meal_rate(
    db: Session,
    mess_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> float:
    """
    Calculate meal rate for a mess.
    Formula: total_expense ÷ total_meals
    
    Args:
        db: Database session
        mess_id: Mess ID
        start_date: Start date for calculation
        end_date: End date for calculation
        
    Returns:
        float: Meal rate per meal
    """
    if not start_date:
        start_date = date.today().replace(day=1)
    if not end_date:
        end_date = date.today()
    
    # Get total expenses
    total_expense = db.query(Expense).filter(
        Expense.mess_id == mess_id,
        Expense.expense_date >= start_date,
        Expense.expense_date <= end_date
    ).with_entities(
        db.func.sum(Expense.amount)
    ).scalar() or 0.0
    
    # Get total meals
    total_meals = db.query(MealAttendance).filter(
        MealAttendance.mess_id == mess_id,
        MealAttendance.meal_date >= start_date,
        MealAttendance.meal_date <= end_date,
        MealAttendance.is_attending == True
    ).count()
    
    if total_meals == 0:
        return 0.0
    
    return round(total_expense / total_meals, 2)


def calculate_user_balance(
    db: Session,
    mess_id: int,
    user_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> Dict[str, Any]:
    """
    Calculate user's balance in a mess.
    
    Args:
        db: Database session
        mess_id: Mess ID
        user_id: User ID
        start_date: Start date for calculation
        end_date: End date for calculation
        
    Returns:
        dict: Balance information
    """
    if not start_date:
        start_date = date.today().replace(day=1)
    if not end_date:
        end_date = date.today()
    
    # Get user's total expenses
    user_expenses = db.query(Expense).filter(
        Expense.mess_id == mess_id,
        Expense.user_id == user_id,
        Expense.expense_date >= start_date,
        Expense.expense_date <= end_date
    ).with_entities(
        db.func.sum(Expense.amount)
    ).scalar() or 0.0
    
    # Get user's total meals
    user_meals = db.query(MealAttendance).filter(
        MealAttendance.mess_id == mess_id,
        MealAttendance.user_id == user_id,
        MealAttendance.meal_date >= start_date,
        MealAttendance.meal_date <= end_date,
        MealAttendance.is_attending == True
    ).count()
    
    # Calculate meal rate
    meal_rate = calculate_meal_rate(db, mess_id, start_date, end_date)
    
    # Calculate balance
    user_cost = user_meals * meal_rate
    balance = user_expenses - user_cost
    
    return {
        "user_expenses": round(user_expenses, 2),
        "user_meals": user_meals,
        "meal_rate": meal_rate,
        "user_cost": round(user_cost, 2),
        "balance": round(balance, 2),
        "status": "credit" if balance > 0 else "debit" if balance < 0 else "settled"
    }


def get_date_range_for_month(year: int, month: int) -> tuple:
    """
    Get start and end date for a given month.
    
    Args:
        year: Year
        month: Month (1-12)
        
    Returns:
        tuple: (start_date, end_date)
    """
    start_date = date(year, month, 1)
    
    if month == 12:
        end_date = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = date(year, month + 1, 1) - timedelta(days=1)
    
    return start_date, end_date


def generate_calendar_data(
    db: Session,
    mess_id: int,
    user_id: int,
    year: int,
    month: int
) -> List[Dict[str, Any]]:
    """
    Generate calendar data for a user's meals in a month.
    
    Args:
        db: Database session
        mess_id: Mess ID
        user_id: User ID
        year: Year
        month: Month
        
    Returns:
        list: Calendar data with meal attendance
    """
    start_date, end_date = get_date_range_for_month(year, month)
    
    # Get all meals for the month
    meals = db.query(MealAttendance).filter(
        MealAttendance.mess_id == mess_id,
        MealAttendance.user_id == user_id,
        MealAttendance.meal_date >= start_date,
        MealAttendance.meal_date <= end_date
    ).all()
    
    # Create calendar data
    calendar_data = []
    current_date = start_date
    
    while current_date <= end_date:
        day_meals = [m for m in meals if m.meal_date == current_date]
        
        day_data = {
            "date": current_date.isoformat(),
            "breakfast": None,
            "lunch": None,
            "dinner": None,
        }
        
        for meal in day_meals:
            day_data[meal.meal_type.value] = {
                "is_attending": meal.is_attending,
                "is_overridden": meal.is_overridden
            }
        
        calendar_data.append(day_data)
        current_date += timedelta(days=1)
    
    return calendar_data
