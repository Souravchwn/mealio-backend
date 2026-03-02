"""Duty rotation API endpoints."""

from typing import List
from datetime import date, datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.mess import MessMember
from app.models.duty import DutyRotation, DutyType, DutyStatus
from app.schemas.duty import (
    DutyRotationCreate,
    DutyRotationUpdate,
    DutyRotationResponse,
    DutyRotateRequest,
)
from app.dependencies import get_current_user, require_admin, get_user_mess_membership

router = APIRouter()


@router.post("", response_model=DutyRotationResponse, status_code=status.HTTP_201_CREATED)
def create_duty(
    duty_data: DutyRotationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a duty assignment (admin only).
    
    - **mess_id**: Mess ID
    - **user_id**: User to assign duty to
    - **duty_type**: Type of duty
    - **duty_date**: Date of duty
    - **notes**: Additional notes (optional)
    """
    # Check if user is admin
    membership = get_user_mess_membership(duty_data.mess_id, current_user, db)
    if not membership.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Check if assigned user is member
    assigned_member = db.query(MessMember).filter(
        MessMember.mess_id == duty_data.mess_id,
        MessMember.user_id == duty_data.user_id,
        MessMember.is_active == True
    ).first()
    
    if not assigned_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is not a member of this mess"
        )
    
    # Create duty
    duty = DutyRotation(
        mess_id=duty_data.mess_id,
        user_id=duty_data.user_id,
        duty_type=duty_data.duty_type,
        duty_date=duty_data.duty_date,
        notes=duty_data.notes,
    )
    
    db.add(duty)
    db.commit()
    db.refresh(duty)
    
    duty.user_name = duty.user.full_name
    return duty


@router.get("", response_model=List[DutyRotationResponse])
def get_duties(
    mess_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    start_date: date = None,
    end_date: date = None,
    duty_type: DutyType = None,
    user_id: int = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get duty rotations for a mess.
    
    - **mess_id**: Mess ID
    - **start_date**: Filter by start date (optional)
    - **end_date**: Filter by end date (optional)
    - **duty_type**: Filter by duty type (optional)
    - **user_id**: Filter by user (optional)
    """
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    # Build query
    query = db.query(DutyRotation).filter(DutyRotation.mess_id == mess_id)
    
    if start_date:
        query = query.filter(DutyRotation.duty_date >= start_date)
    
    if end_date:
        query = query.filter(DutyRotation.duty_date <= end_date)
    
    if duty_type:
        query = query.filter(DutyRotation.duty_type == duty_type)
    
    if user_id:
        query = query.filter(DutyRotation.user_id == user_id)
    
    duties = query.order_by(DutyRotation.duty_date).offset(skip).limit(limit).all()
    
    # Add user names
    for duty in duties:
        duty.user_name = duty.user.full_name
    
    return duties


@router.get("/upcoming/{mess_id}", response_model=List[DutyRotationResponse])
def get_upcoming_duties(
    mess_id: int,
    days: int = 7,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get upcoming duties for the next N days."""
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    start_date = date.today()
    end_date = start_date + timedelta(days=days)
    
    duties = db.query(DutyRotation).filter(
        DutyRotation.mess_id == mess_id,
        DutyRotation.duty_date >= start_date,
        DutyRotation.duty_date <= end_date
    ).order_by(DutyRotation.duty_date).all()
    
    # Add user names
    for duty in duties:
        duty.user_name = duty.user.full_name
    
    return duties


@router.get("/my-duties", response_model=List[DutyRotationResponse])
def get_my_duties(
    mess_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's upcoming duties."""
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    duties = db.query(DutyRotation).filter(
        DutyRotation.mess_id == mess_id,
        DutyRotation.user_id == current_user.id,
        DutyRotation.duty_date >= date.today(),
        DutyRotation.status != DutyStatus.COMPLETED
    ).order_by(DutyRotation.duty_date).all()
    
    # Add user names
    for duty in duties:
        duty.user_name = current_user.full_name
    
    return duties


@router.put("/{duty_id}", response_model=DutyRotationResponse)
def update_duty(
    duty_id: int,
    duty_data: DutyRotationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update duty rotation (admin only for reassignment).
    User can update their own duty status.
    """
    duty = db.query(DutyRotation).filter(DutyRotation.id == duty_id).first()
    if not duty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Duty not found"
        )
    
    # Check if user is member
    membership = get_user_mess_membership(duty.mess_id, current_user, db)
    
    # If changing assignment, require admin
    if duty_data.user_id and duty_data.user_id != duty.user_id:
        if not membership.is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required to reassign duties"
            )
        
        duty.user_id = duty_data.user_id
        duty.is_overridden = True
        duty.overridden_by_id = current_user.id
        duty.override_reason = duty_data.override_reason
    
    # Update status (user can update their own)
    if duty_data.status:
        if duty.user_id != current_user.id and not membership.is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own duty status"
            )
        
        duty.status = duty_data.status
        if duty_data.status == DutyStatus.COMPLETED:
            duty.completed_at = datetime.now(timezone.utc)
    
    # Update notes
    if duty_data.notes is not None:
        duty.notes = duty_data.notes
    
    db.commit()
    db.refresh(duty)
    
    duty.user_name = duty.user.full_name
    return duty


@router.delete("/{duty_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_duty(
    duty_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete duty rotation (admin only)."""
    duty = db.query(DutyRotation).filter(DutyRotation.id == duty_id).first()
    if not duty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Duty not found"
        )
    
    # Check if user is admin
    membership = get_user_mess_membership(duty.mess_id, current_user, db)
    if not membership.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    db.delete(duty)
    db.commit()
    
    return None


@router.post("/rotate", response_model=List[DutyRotationResponse])
def rotate_duties(
    request: DutyRotateRequest,
    mess_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Auto-rotate duties fairly among all active members (admin only).
    
    - **duty_type**: Type of duty to rotate
    - **start_date**: Start date for rotation
    - **end_date**: End date for rotation
    """
    # Check if user is admin
    membership = get_user_mess_membership(mess_id, current_user, db)
    if not membership.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Get all active members
    members = db.query(MessMember).filter(
        MessMember.mess_id == mess_id,
        MessMember.is_active == True
    ).all()
    
    if not members:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active members found"
        )
    
    # Create duties for each day
    created_duties = []
    current_date = request.start_date
    member_index = 0
    
    while current_date <= request.end_date:
        # Assign to next member in rotation
        assigned_member = members[member_index % len(members)]
        
        # Check if duty already exists
        existing = db.query(DutyRotation).filter(
            DutyRotation.mess_id == mess_id,
            DutyRotation.duty_date == current_date,
            DutyRotation.duty_type == request.duty_type
        ).first()
        
        if not existing:
            duty = DutyRotation(
                mess_id=mess_id,
                user_id=assigned_member.user_id,
                duty_type=request.duty_type,
                duty_date=current_date,
            )
            db.add(duty)
            created_duties.append(duty)
        
        current_date += timedelta(days=1)
        member_index += 1
    
    db.commit()
    
    # Refresh and add user names
    for duty in created_duties:
        db.refresh(duty)
        duty.user_name = duty.user.full_name
    
    return created_duties
