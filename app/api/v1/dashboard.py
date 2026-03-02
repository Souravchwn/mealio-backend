"""Dashboard API endpoints."""

from typing import List
from datetime import date, datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.user import User
from app.models.meal import MealAttendance, MealType
from app.models.expense import Expense
from app.models.duty import DutyRotation
from app.models.inventory import Inventory
from app.models.mess import Mess, MessMember
from app.schemas.dashboard import DashboardSummary, DashboardCalendar, CalendarData
from app.schemas.meal import MealSummary, UserMealSummary
from app.schemas.expense import UserBalanceResponse
from app.dependencies import get_current_user, get_user_mess_membership
from app.core.utils import calculate_meal_rate, calculate_user_balance

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    mess_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get dashboard summary for a mess.
    
    - **mess_id**: Mess ID
    """
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    # Get mess details
    mess = db.query(Mess).filter(Mess.id == mess_id).first()
    if not mess:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mess not found"
        )
    
    # Total members
    total_members = db.query(MessMember).filter(
        MessMember.mess_id == mess_id,
        MessMember.is_active == True
    ).count()
    
    # Today's meals
    today = date.today()
    today_attendance = db.query(MealAttendance).filter(
        MealAttendance.mess_id == mess_id,
        MealAttendance.meal_date == today,
        MealAttendance.is_attending == True
    ).all()
    
    breakfast_count = sum(1 for a in today_attendance if a.meal_type == MealType.BREAKFAST)
    lunch_count = sum(1 for a in today_attendance if a.meal_type == MealType.LUNCH)
    dinner_count = sum(1 for a in today_attendance if a.meal_type == MealType.DINNER)
    
    today_meals = MealSummary(
        date=today,
        breakfast=breakfast_count,
        lunch=lunch_count,
        dinner=dinner_count,
        total=breakfast_count + lunch_count + dinner_count
    )
    
    # This month's meals
    first_day = today.replace(day=1)
    this_month_meals = db.query(func.count(MealAttendance.id)).filter(
        MealAttendance.mess_id == mess_id,
        MealAttendance.meal_date >= first_day,
        MealAttendance.is_attending == True
    ).scalar() or 0
    
    # This month's expenses
    this_month_expenses = db.query(func.sum(Expense.amount)).filter(
        Expense.mess_id == mess_id,
        Expense.expense_date >= first_day
    ).scalar() or 0.0
    
    # Meal rate
    meal_rate = calculate_meal_rate(db, mess_id, first_day, today)
    
    # User balance
    user_balance = calculate_user_balance(db, mess_id, current_user.id)
    user_balance_response = UserBalanceResponse(
        user_id=current_user.id,
        user_name=current_user.full_name,
        user_expenses=user_balance["user_expenses"],
        user_meals=user_balance["user_meals"],
        meal_rate=user_balance["meal_rate"],
        user_cost=user_balance["user_cost"],
        balance=user_balance["balance"],
        status=user_balance["status"]
    )
    
    # Upcoming duties (next 7 days)
    next_week = today + timedelta(days=7)
    upcoming_duties = db.query(DutyRotation).filter(
        DutyRotation.mess_id == mess_id,
        DutyRotation.duty_date >= today,
        DutyRotation.duty_date <= next_week
    ).order_by(DutyRotation.duty_date).all()
    
    # Low stock items
    low_stock_items = db.query(Inventory).filter(
        Inventory.mess_id == mess_id,
        Inventory.is_low_stock == True
    ).order_by(Inventory.item_name).all()
    
    return DashboardSummary(
        mess_id=mess_id,
        mess_name=mess.name,
        total_members=total_members,
        today_meals=today_meals,
        this_month_meals=this_month_meals,
        this_month_expenses=this_month_expenses,
        meal_rate=meal_rate,
        user_balance=user_balance_response,
        upcoming_duties=upcoming_duties,
        low_stock_items=low_stock_items
    )


@router.get("/calendar", response_model=DashboardCalendar)
def get_dashboard_calendar(
    mess_id: int,
    year: int,
    month: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get calendar data for a specific month showing user's meal attendance.
    
    - **mess_id**: Mess ID
    - **year**: Year (e.g., 2024)
    - **month**: Month (1-12)
    """
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    # Validate month/year
    if month < 1 or month > 12:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid month"
        )
    
    # Get first and last day of month
    first_day = date(year, month, 1)
    if month == 12:
        last_day = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        last_day = date(year, month + 1, 1) - timedelta(days=1)
    
    # Get all attendance for user in this month
    attendance_records = db.query(MealAttendance).filter(
        MealAttendance.mess_id == mess_id,
        MealAttendance.user_id == current_user.id,
        MealAttendance.meal_date >= first_day,
        MealAttendance.meal_date <= last_day
    ).all()
    
    # Build calendar data
    days = []
    current_date = first_day
    
    while current_date <= last_day:
        day_attendance = [a for a in attendance_records if a.meal_date == current_date and a.is_attending]
        
        day_data = {
            "date": current_date.isoformat(),
            "day": current_date.day,
            "weekday": current_date.strftime("%A"),
            "meals": {
                "breakfast": any(a.meal_type == MealType.BREAKFAST for a in day_attendance),
                "lunch": any(a.meal_type == MealType.LUNCH for a in day_attendance),
                "dinner": any(a.meal_type == MealType.DINNER for a in day_attendance),
            },
            "total_meals": len(day_attendance)
        }
        
        days.append(day_data)
        current_date += timedelta(days=1)
    
    calendar_data = CalendarData(
        year=year,
        month=month,
        days=days
    )
    
    return DashboardCalendar(
        mess_id=mess_id,
        user_id=current_user.id,
        calendar=calendar_data
    )
