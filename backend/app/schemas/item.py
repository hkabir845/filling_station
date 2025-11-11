"""
Item/Product Schemas
"""
from pydantic import BaseModel
from typing import Optional
from decimal import Decimal

from app.models.item import ItemType


class ItemBase(BaseModel):
    """Base item schema"""
    name: str
    description: Optional[str] = None
    item_type: ItemType
    unit_price: Decimal
    cost: Decimal
    unit: str = "each"
    category: Optional[str] = None
    pos_category: str = "general"
    barcode: Optional[str] = None
    is_taxable: bool = True
    is_pos_available: bool = True


class ItemCreate(ItemBase):
    """Create item schema"""
    company_id: int
    quantity_on_hand: Optional[Decimal] = Decimal("0.00")


class ItemUpdate(BaseModel):
    """Update item schema"""
    name: Optional[str] = None
    description: Optional[str] = None
    unit_price: Optional[Decimal] = None
    cost: Optional[Decimal] = None
    quantity_on_hand: Optional[Decimal] = None
    category: Optional[str] = None
    pos_category: Optional[str] = None
    barcode: Optional[str] = None
    is_taxable: Optional[bool] = None
    is_pos_available: Optional[bool] = None
    item_type: Optional[ItemType] = None


class ItemResponse(ItemBase):
    """Item response schema"""
    id: int
    item_number: str
    quantity_on_hand: Decimal
    
    class Config:
        from_attributes = True

















