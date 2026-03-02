"""Inventory management API endpoints."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.user import User
from app.models.inventory import Inventory
from app.schemas.inventory import (
    InventoryCreate,
    InventoryUpdate,
    InventoryResponse,
    InventoryAdjustment,
)
from app.dependencies import get_current_user, get_user_mess_membership

router = APIRouter()


@router.post("", response_model=InventoryResponse, status_code=status.HTTP_201_CREATED)
def add_inventory_item(
    item_data: InventoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add a new inventory item.
    
    - **mess_id**: Mess ID
    - **item_name**: Name of the item
    - **category**: Category (optional)
    - **quantity**: Current quantity
    - **unit**: Unit of measurement
    - **min_quantity**: Minimum quantity threshold
    - **notes**: Additional notes (optional)
    """
    # Check if user is member
    membership = get_user_mess_membership(item_data.mess_id, current_user, db)
    
    # Create inventory item
    inventory = Inventory(
        mess_id=item_data.mess_id,
        item_name=item_data.item_name,
        category=item_data.category,
        quantity=item_data.quantity,
        unit=item_data.unit,
        min_quantity=item_data.min_quantity,
        notes=item_data.notes,
        is_low_stock=item_data.quantity <= item_data.min_quantity
    )
    
    db.add(inventory)
    db.commit()
    db.refresh(inventory)
    
    return inventory


@router.get("", response_model=List[InventoryResponse])
def get_inventory_items(
    mess_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    category: Optional[str] = None,
    low_stock_only: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all inventory items for a mess.
    
    - **mess_id**: Mess ID
    - **category**: Filter by category (optional)
    - **low_stock_only**: Show only low stock items (optional)
    """
    # Check if user is member
    membership = get_user_mess_membership(mess_id, current_user, db)
    
    # Query inventory
    query = db.query(Inventory).filter(Inventory.mess_id == mess_id)
    
    if category:
        query = query.filter(Inventory.category == category)
    
    if low_stock_only:
        query = query.filter(Inventory.is_low_stock == True)
    
    items = query.order_by(Inventory.item_name).offset(skip).limit(limit).all()
    return items


@router.get("/{item_id}", response_model=InventoryResponse)
def get_inventory_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific inventory item."""
    item = db.query(Inventory).filter(Inventory.id == item_id).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory item not found"
        )
    
    # Check if user is member
    membership = get_user_mess_membership(item.mess_id, current_user, db)
    
    return item


@router.put("/{item_id}", response_model=InventoryResponse)
def update_inventory_item(
    item_id: int,
    update_data: InventoryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an inventory item."""
    item = db.query(Inventory).filter(Inventory.id == item_id).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory item not found"
        )
    
    # Check if user is member
    membership = get_user_mess_membership(item.mess_id, current_user, db)
    
    # Update fields
    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(item, key, value)
    
    # Check low stock
    if 'quantity' in update_dict or 'min_quantity' in update_dict:
        item.is_low_stock = item.quantity <= item.min_quantity
    
    db.commit()
    db.refresh(item)
    
    return item


@router.post("/{item_id}/adjust", response_model=InventoryResponse)
def adjust_inventory_quantity(
    item_id: int,
    adjustment: InventoryAdjustment,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Adjust inventory quantity (add or subtract).
    
    - **quantity_change**: Amount to add (positive) or subtract (negative)
    - **notes**: Reason for adjustment (optional)
    """
    item = db.query(Inventory).filter(Inventory.id == item_id).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory item not found"
        )
    
    # Check if user is member
    membership = get_user_mess_membership(item.mess_id, current_user, db)
    
    # Adjust quantity
    new_quantity = item.quantity + adjustment.quantity_change
    
    if new_quantity < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient quantity"
        )
    
    item.quantity = new_quantity
    item.is_low_stock = item.quantity <= item.min_quantity
    
    if adjustment.notes:
        item.notes = adjustment.notes
    
    db.commit()
    db.refresh(item)
    
    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_inventory_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an inventory item."""
    item = db.query(Inventory).filter(Inventory.id == item_id).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory item not found"
        )
    
    # Check if user is member
    membership = get_user_mess_membership(item.mess_id, current_user, db)
    
    db.delete(item)
    db.commit()
    
    return None
