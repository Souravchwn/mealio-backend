"""Mess management API endpoints."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.mess import Mess, MessMember
from app.schemas.mess import (
    MessCreate,
    MessUpdate,
    MessResponse,
    MessDetailResponse,
    JoinMessRequest,
    AddMemberRequest,
    UpdateMemberRequest,
    MessMemberResponse,
)
from app.dependencies import get_current_user, require_admin, get_user_mess_membership
from app.core.security import generate_invite_code

router = APIRouter()


@router.post("", response_model=MessDetailResponse, status_code=status.HTTP_201_CREATED)
def create_mess(
    mess_data: MessCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new mess. User becomes admin automatically.
    
    - **name**: Mess name
    - **description**: Mess description (optional)
    - **address**: Mess address (optional)
    - **max_members**: Maximum number of members (default: 20)
    """
    # Generate unique invite code
    invite_code = generate_invite_code()
    while db.query(Mess).filter(Mess.invite_code == invite_code).first():
        invite_code = generate_invite_code()
    
    # Create mess
    new_mess = Mess(
        name=mess_data.name,
        description=mess_data.description,
        address=mess_data.address,
        max_members=mess_data.max_members,
        invite_code=invite_code,
    )
    
    db.add(new_mess)
    db.flush()
    
    # Add creator as admin member
    member = MessMember(
        mess_id=new_mess.id,
        user_id=current_user.id,
        is_admin=True,
    )
    
    db.add(member)
    db.commit()
    db.refresh(new_mess)
    
    # Load members
    new_mess.member_count = 1
    
    return new_mess


@router.get("/{mess_id}", response_model=MessDetailResponse)
def get_mess(
    mess_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get mess details."""
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    mess = db.query(Mess).filter(Mess.id == mess_id).first()
    if not mess:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mess not found"
        )
    
    mess.member_count = len(mess.members)
    return mess


@router.put("/{mess_id}", response_model=MessResponse)
def update_mess(
    mess_id: int,
    mess_data: MessUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update mess details (admin only)."""
    # Check admin access
    require_admin(mess_id, current_user, db)
    mess = db.query(Mess).filter(Mess.id == mess_id).first()
    if not mess:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mess not found"
        )
    
    # Update fields
    update_data = mess_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(mess, field, value)
    
    db.commit()
    db.refresh(mess)
    
    mess.member_count = len(mess.members)
    return mess


@router.post("/{mess_id}/join", response_model=MessMemberResponse, status_code=status.HTTP_201_CREATED)
def join_mess(
    mess_id: int,
    request: JoinMessRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Join a mess using invite code."""
    mess = db.query(Mess).filter(
        Mess.id == mess_id,
        Mess.invite_code == request.invite_code
    ).first()
    
    if not mess:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid mess or invite code"
        )
    
    if not mess.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mess is not active"
        )
    
    # Check if already member
    existing_member = db.query(MessMember).filter(
        MessMember.mess_id == mess_id,
        MessMember.user_id == current_user.id
    ).first()
    
    if existing_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You are already a member of this mess"
        )
    
    # Check member limit
    member_count = db.query(MessMember).filter(
        MessMember.mess_id == mess_id,
        MessMember.is_active == True
    ).count()
    
    if member_count >= mess.max_members:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mess has reached maximum member capacity"
        )
    
    # Add member
    new_member = MessMember(
        mess_id=mess_id,
        user_id=current_user.id,
        is_admin=False,
    )
    
    db.add(new_member)
    db.commit()
    db.refresh(new_member)
    
    return new_member


@router.get("/{mess_id}/members", response_model=List[MessMemberResponse])
def get_mess_members(
    mess_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all members of a mess."""
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    members = db.query(MessMember).filter(
        MessMember.mess_id == mess_id,
        MessMember.is_active == True
    ).all()
    
    return members


@router.post("/{mess_id}/members", response_model=MessMemberResponse, status_code=status.HTTP_201_CREATED)
def add_member(
    mess_id: int,
    request: AddMemberRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a member to mess by email (admin only)."""
    # Check admin access
    require_admin(mess_id, current_user, db)
    # Find user by email
    user = db.query(User).filter(User.email == request.user_email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if already member
    existing_member = db.query(MessMember).filter(
        MessMember.mess_id == mess_id,
        MessMember.user_id == user.id
    ).first()
    
    if existing_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already a member"
        )
    
    # Add member
    new_member = MessMember(
        mess_id=mess_id,
        user_id=user.id,
        is_admin=request.is_admin,
    )
    
    db.add(new_member)
    db.commit()
    db.refresh(new_member)
    
    return new_member


@router.put("/{mess_id}/members/{user_id}", response_model=MessMemberResponse)
def update_member(
    mess_id: int,
    user_id: int,
    request: UpdateMemberRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update member role (admin only)."""
    # Check admin access
    require_admin(mess_id, current_user, db)
    member = db.query(MessMember).filter(
        MessMember.mess_id == mess_id,
        MessMember.user_id == user_id
    ).first()
    
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )
    
    # Update fields
    update_data = request.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(member, field, value)
    
    db.commit()
    db.refresh(member)
    
    return member


@router.delete("/{mess_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_member(
    mess_id: int,
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove a member from mess (admin only)."""
    # Check admin access
    require_admin(mess_id, current_user, db)
    member = db.query(MessMember).filter(
        MessMember.mess_id == mess_id,
        MessMember.user_id == user_id
    ).first()
    
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )
    
    # Prevent removing the last admin
    if member.is_admin:
        admin_count = db.query(MessMember).filter(
            MessMember.mess_id == mess_id,
            MessMember.is_admin == True,
            MessMember.is_active == True
        ).count()
        
        if admin_count <= 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot remove the last admin"
            )
    
    db.delete(member)
    db.commit()
    
    return None


@router.post("/{mess_id}/leave", status_code=status.HTTP_204_NO_CONTENT)
def leave_mess(
    mess_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Leave a mess."""
    member = db.query(MessMember).filter(
        MessMember.mess_id == mess_id,
        MessMember.user_id == current_user.id
    ).first()
    
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="You are not a member of this mess"
        )
    
    # Prevent last admin from leaving
    if member.is_admin:
        admin_count = db.query(MessMember).filter(
            MessMember.mess_id == mess_id,
            MessMember.is_admin == True,
            MessMember.is_active == True
        ).count()
        
        if admin_count <= 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You are the last admin. Transfer admin rights before leaving"
            )
    
    db.delete(member)
    db.commit()
    
    return None


@router.get("", response_model=List[MessResponse])
def get_my_messes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all messes where current user is a member."""
    memberships = db.query(MessMember).filter(
        MessMember.user_id == current_user.id,
        MessMember.is_active == True
    ).all()
    
    messes = []
    for membership in memberships:
        mess = membership.mess
        mess.member_count = len(mess.members)
        messes.append(mess)
    
    return messes
