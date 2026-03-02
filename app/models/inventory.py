"""Inventory model."""

from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Integer, String, Numeric, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class InventoryUnit(str, enum.Enum):
    """Inventory unit enumeration."""
    KG = "kg"
    GRAM = "gram"
    LITER = "liter"
    ML = "ml"
    PIECE = "piece"
    PACKET = "packet"
    BOX = "box"


class Inventory(Base):
    """Inventory model for tracking mess supplies."""

    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, index=True)
    mess_id = Column(Integer, ForeignKey("messes.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Item details
    item_name = Column(String(255), nullable=False, index=True)
    category = Column(String(100), nullable=True)
    quantity = Column(Numeric(12, 2), nullable=False, default=0)
    unit = Column(Enum(InventoryUnit), nullable=False)
    
    # Stock management
    min_quantity = Column(Numeric(12, 2), nullable=False, default=0)
    is_low_stock = Column(Boolean, default=False, nullable=False)
    
    # Additional info
    notes = Column(Text, nullable=True)
    last_purchased_date = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    mess = relationship("Mess", back_populates="inventory_items")

    def __repr__(self):
        return f"<Inventory(id={self.id}, item='{self.item_name}', quantity={self.quantity} {self.unit})>"
