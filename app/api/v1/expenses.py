"""Expense management API endpoints."""

from typing import List, Optional
from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.user import User
from app.models.expense import Expense, ExpenseCategory
from app.schemas.expense import (
    ExpenseCreate,
    ExpenseUpdate,
    ExpenseResponse,
    ExpenseSummary,
    UserBalanceResponse,
)
from app.dependencies import get_current_user, get_user_mess_membership
from app.core.utils import calculate_user_balance

router = APIRouter()


@router.post("", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
def add_expense(
    expense_data: ExpenseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add a new expense.
    
    - **mess_id**: Mess ID
    - **amount**: Expense amount (must be positive)
    - **category**: Expense category
    - **description**: Expense description
    - **notes**: Additional notes (optional)
    - **expense_date**: Date of expense (optional, defaults to now)
    """
    # Check if user is member
    membership = get_user_mess_membership(expense_data.mess_id, current_user, db)
    
    # Create expense
    expense = Expense(
        mess_id=expense_data.mess_id,
        user_id=current_user.id,
        amount=expense_data.amount,
        category=expense_data.category,
        description=expense_data.description,
        notes=expense_data.notes,
        expense_date=expense_data.expense_date or datetime.now(timezone.utc),
    )
    
    db.add(expense)
    db.commit()
    db.refresh(expense)
    
    # Add user name to response
    expense.user_name = current_user.full_name
    
    return expense


@router.get("", response_model=List[ExpenseResponse])
def get_expenses(
    mess_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    category: Optional[ExpenseCategory] = None,
    user_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get expenses for a mess.
    
    - **mess_id**: Mess ID
    - **start_date**: Filter by start date (optional)
    - **end_date**: Filter by end date (optional)
    - **category**: Filter by category (optional)
    - **user_id**: Filter by user (optional)
    """
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    # Build query
    query = db.query(Expense).filter(Expense.mess_id == mess_id)
    
    if start_date:
        query = query.filter(Expense.expense_date >= start_date)
    
    if end_date:
        query = query.filter(Expense.expense_date <= end_date)
    
    if category:
        query = query.filter(Expense.category == category)
    
    if user_id:
        query = query.filter(Expense.user_id == user_id)
    
    expenses = query.order_by(Expense.expense_date.desc()).offset(skip).limit(limit).all()
    
    # Add user names
    for expense in expenses:
        expense.user_name = expense.user.full_name
    
    return expenses


@router.get("/{expense_id}", response_model=ExpenseResponse)
def get_expense(
    expense_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a single expense by ID."""
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )
    
    # Check if user is member
    membership = get_user_mess_membership(expense.mess_id, current_user, db)
    
    expense.user_name = expense.user.full_name
    return expense


@router.put("/{expense_id}", response_model=ExpenseResponse)
def update_expense(
    expense_id: int,
    expense_data: ExpenseUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an expense (only by creator or admin)."""
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )
    
    # Check if user is creator or admin
    membership = get_user_mess_membership(expense.mess_id, current_user, db)
    
    if expense.user_id != current_user.id and not membership.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own expenses"
        )
    
    # Update fields
    update_data = expense_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(expense, field, value)
    
    expense.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(expense)
    
    expense.user_name = expense.user.full_name
    return expense


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    expense_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an expense (only by creator or admin)."""
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )
    
    # Check if user is creator or admin
    membership = get_user_mess_membership(expense.mess_id, current_user, db)
    
    if expense.user_id != current_user.id and not membership.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own expenses"
        )
    
    db.delete(expense)
    db.commit()
    
    return None


@router.get("/summary/{mess_id}", response_model=ExpenseSummary)
def get_expense_summary(
    mess_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get expense summary for a mess."""
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    if not start_date:
        start_date = date.today().replace(day=1)
    if not end_date:
        end_date = date.today()
    
    # Get expenses
    expenses = db.query(Expense).filter(
        Expense.mess_id == mess_id,
        Expense.expense_date >= start_date,
        Expense.expense_date <= end_date
    ).all()
    
    # Calculate totals
    total_expenses = sum(e.amount for e in expenses)
    
    # Group by category
    expense_by_category = {}
    for expense in expenses:
        category = expense.category.value
        if category not in expense_by_category:
            expense_by_category[category] = 0
        expense_by_category[category] += expense.amount
    
    # Group by user
    expense_by_user_dict = {}
    for expense in expenses:
        user_id = expense.user_id
        if user_id not in expense_by_user_dict:
            expense_by_user_dict[user_id] = {
                "user_id": user_id,
                "user_name": expense.user.full_name,
                "total_expenses": 0
            }
        expense_by_user_dict[user_id]["total_expenses"] += expense.amount
    
    expense_by_user = list(expense_by_user_dict.values())
    
    return ExpenseSummary(
        total_expenses=round(total_expenses, 2),
        expense_by_category={k: round(v, 2) for k, v in expense_by_category.items()},
        expense_by_user=expense_by_user
    )


@router.get("/balance/{mess_id}", response_model=UserBalanceResponse)
def get_user_balance(
    mess_id: int,
    user_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user balance for a mess.
    Shows how much the user has spent vs. their meal cost.
    """
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    # If user_id not provided, use current user
    target_user_id = user_id or current_user.id
    
    # Non-admin users can only view their own balance
    if not membership.is_admin and target_user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own balance"
        )
    
    # Get user info
    target_user = db.query(User).filter(User.id == target_user_id).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Calculate balance
    balance_data = calculate_user_balance(db, mess_id, target_user_id, start_date, end_date)
    
    return UserBalanceResponse(
        user_id=target_user_id,
        user_name=target_user.full_name,
        **balance_data
    )
