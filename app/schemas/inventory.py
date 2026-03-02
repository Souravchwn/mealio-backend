"""Inventory schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

from app.models.inventory import InventoryUnit


from decimal import Decimal

class InventoryBase(BaseModel):
    """Base inventory schema."""
    item_name: str = Field(..., min_length=1, max_length=255)
    category: Optional[str] = Field(None, max_length=100)
    quantity: Decimal = Field(..., ge=0, decimal_places=2)
    unit: InventoryUnit
    min_quantity: Decimal = Field(0, ge=0, decimal_places=2)
    notes: Optional[str] = None


class InventoryCreate(InventoryBase):
    """Schema for creating inventory item."""
    mess_id: int


class InventoryUpdate(BaseModel):
    """Schema for updating inventory item."""
    item_name: Optional[str] = Field(None, min_length=1, max_length=255)
    category: Optional[str] = Field(None, max_length=100)
    quantity: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    unit: Optional[InventoryUnit] = None
    min_quantity: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    notes: Optional[str] = None


class InventoryResponse(InventoryBase):
    """Schema for inventory response."""
    id: int
    mess_id: int
    is_low_stock: bool
    last_purchased_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class InventoryAdjustment(BaseModel):
    """Schema for inventory adjustment."""
    quantity_change: Decimal
    notes: Optional[str] = None
