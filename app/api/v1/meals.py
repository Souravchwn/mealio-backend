"""Meal attendance API endpoints."""

from typing import List, Optional
from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.meal import MealAttendance, MealType
from app.schemas.meal import (
    MealAttendanceCreate,
    MealAttendanceUpdate,
    MealAttendanceResponse,
    MealSummary,
    UserMealSummary,
    MealRateResponse,
)
from app.dependencies import get_current_user, require_admin, get_user_mess_membership
from app.core.utils import calculate_meal_rate

router = APIRouter()


@router.post("/attendance", response_model=MealAttendanceResponse, status_code=status.HTTP_201_CREATED)
def mark_attendance(
    attendance_data: MealAttendanceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Mark meal attendance for current user.
    
    - **mess_id**: Mess ID
    - **meal_date**: Date of the meal
    - **meal_type**: Type of meal (breakfast/lunch/dinner)
    - **is_attending**: Whether attending the meal (default: true)
    """
    # Check if user is member
    membership = get_user_mess_membership(attendance_data.mess_id, current_user, db)
    
    # Check if attendance already exists
    existing = db.query(MealAttendance).filter(
        MealAttendance.mess_id == attendance_data.mess_id,
        MealAttendance.user_id == current_user.id,
        MealAttendance.meal_date == attendance_data.meal_date,
        MealAttendance.meal_type == attendance_data.meal_type
    ).first()
    
    if existing:
        # Update existing attendance
        existing.is_attending = attendance_data.is_attending
        existing.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(existing)
        return existing
    
    # Create new attendance
    attendance = MealAttendance(
        mess_id=attendance_data.mess_id,
        user_id=current_user.id,
        meal_date=attendance_data.meal_date,
        meal_type=attendance_data.meal_type,
        is_attending=attendance_data.is_attending,
    )
    
    db.add(attendance)
    db.commit()
    db.refresh(attendance)
    
    return attendance


@router.get("/attendance", response_model=List[MealAttendanceResponse])
def get_attendance(
    mess_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    user_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get meal attendance records.
    
    - **mess_id**: Mess ID
    - **start_date**: Start date (optional)
    - **end_date**: End date (optional)
    - **user_id**: Filter by user (optional, defaults to current user)
    """
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    # Build query
    query = db.query(MealAttendance).filter(MealAttendance.mess_id == mess_id)
    
    # If not admin, only show own attendance
    if not membership.is_admin and user_id and user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own attendance"
        )
    
    if user_id:
        query = query.filter(MealAttendance.user_id == user_id)
    else:
        query = query.filter(MealAttendance.user_id == current_user.id)
    
    if start_date:
        query = query.filter(MealAttendance.meal_date >= start_date)
    
    if end_date:
        query = query.filter(MealAttendance.meal_date <= end_date)
    
    attendances = query.order_by(MealAttendance.meal_date.desc()).offset(skip).limit(limit).all()
    
    return attendances


@router.put("/attendance/{attendance_id}", response_model=MealAttendanceResponse)
def update_attendance(
    attendance_id: int,
    update_data: MealAttendanceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update meal attendance (admin override).
    
    - **is_attending**: Updated attendance status
    - **override_reason**: Reason for override (optional)
    """
    attendance = db.query(MealAttendance).filter(MealAttendance.id == attendance_id).first()
    if not attendance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attendance record not found"
        )
    
    # Check if user is admin or owner
    membership = get_user_mess_membership(attendance.mess_id, current_user, db)
    
    if attendance.user_id != current_user.id and not membership.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own attendance"
        )
    
    # Update attendance
    attendance.is_attending = update_data.is_attending
    
    if membership.is_admin and attendance.user_id != current_user.id:
        attendance.is_overridden = True
        attendance.overridden_by_id = current_user.id
        attendance.override_reason = update_data.override_reason
    
    attendance.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(attendance)
    
    return attendance


@router.delete("/attendance/{attendance_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_attendance(
    attendance_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete meal attendance."""
    attendance = db.query(MealAttendance).filter(MealAttendance.id == attendance_id).first()
    if not attendance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attendance record not found"
        )
    
    # Check if user is owner or admin
    membership = get_user_mess_membership(attendance.mess_id, current_user, db)
    
    if attendance.user_id != current_user.id and not membership.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own attendance"
        )
    
    db.delete(attendance)
    db.commit()
    
    return None


@router.get("/summary/daily", response_model=List[MealSummary])
def get_daily_summary(
    mess_id: int,
    start_date: date,
    end_date: date,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get daily meal summary for a mess."""
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    # Get attendance records
    attendances = db.query(MealAttendance).filter(
        MealAttendance.mess_id == mess_id,
        MealAttendance.meal_date >= start_date,
        MealAttendance.meal_date <= end_date,
        MealAttendance.is_attending == True
    ).all()
    
    # Group by date
    summary_dict = {}
    for attendance in attendances:
        date_key = attendance.meal_date
        if date_key not in summary_dict:
            summary_dict[date_key] = {"breakfast": 0, "lunch": 0, "dinner": 0}
        
        summary_dict[date_key][attendance.meal_type.value] += 1
    
    # Convert to list
    summaries = []
    for meal_date, counts in summary_dict.items():
        summaries.append(MealSummary(
            date=meal_date,
            breakfast=counts["breakfast"],
            lunch=counts["lunch"],
            dinner=counts["dinner"],
            total=sum(counts.values())
        ))
    
    return sorted(summaries, key=lambda x: x.date)


@router.get("/summary/user", response_model=List[UserMealSummary])
def get_user_summary(
    mess_id: int,
    start_date: date,
    end_date: date,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get meal summary by user for a mess."""
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    # Get attendance records with user info
    attendances = db.query(MealAttendance).join(User).filter(
        MealAttendance.mess_id == mess_id,
        MealAttendance.meal_date >= start_date,
        MealAttendance.meal_date <= end_date,
        MealAttendance.is_attending == True
    ).all()
    
    # Group by user
    user_summary = {}
    for attendance in attendances:
        user_id = attendance.user_id
        if user_id not in user_summary:
            user_summary[user_id] = {
                "user_name": attendance.user.full_name,
                "breakfast": 0,
                "lunch": 0,
                "dinner": 0
            }
        
        user_summary[user_id][attendance.meal_type.value] += 1
    
    # Convert to list
    summaries = []
    for user_id, data in user_summary.items():
        summaries.append(UserMealSummary(
            user_id=user_id,
            user_name=data["user_name"],
            breakfast_count=data["breakfast"],
            lunch_count=data["lunch"],
            dinner_count=data["dinner"],
            total_meals=data["breakfast"] + data["lunch"] + data["dinner"]
        ))
    
    return sorted(summaries, key=lambda x: x.total_meals, reverse=True)


@router.get("/rate", response_model=MealRateResponse)
def get_meal_rate(
    mess_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get meal rate for a mess."""
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    if not start_date:
        start_date = date.today().replace(day=1)
    if not end_date:
        end_date = date.today()
    
    meal_rate = calculate_meal_rate(db, mess_id, start_date, end_date)
    
    # Get totals
    from app.models.expense import Expense
    
    total_expenses = db.query(Expense).filter(
        Expense.mess_id == mess_id,
        Expense.expense_date >= start_date,
        Expense.expense_date <= end_date
    ).with_entities(db.func.sum(Expense.amount)).scalar() or 0.0
    
    total_meals = db.query(MealAttendance).filter(
        MealAttendance.mess_id == mess_id,
        MealAttendance.meal_date >= start_date,
        MealAttendance.meal_date <= end_date,
        MealAttendance.is_attending == True
    ).count()
    
    return MealRateResponse(
        mess_id=mess_id,
        start_date=start_date,
        end_date=end_date,
        total_expenses=round(total_expenses, 2),
        total_meals=total_meals,
        meal_rate=meal_rate
    )
