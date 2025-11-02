"""
Bill (Purchase) Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal

class BillLineBase(BaseModel):
    """Base schema for bill line"""
    item_id: int
    description: Optional[str] = None
    quantity: Decimal
    unit_price: Decimal
    amount: Decimal

class BillLineCreate(BillLineBase):
    """Schema for creating bill line"""
    pass

class BillLineResponse(BillLineBase):
    """Schema for bill line response"""
    id: int
    bill_id: int

    class Config:
        from_attributes = True

class BillBase(BaseModel):
    """Base schema for bill"""
    vendor_id: int
    bill_date: date = Field(default_factory=date.today)
    due_date: Optional[date] = None
    bill_number: Optional[str] = None
    reference: Optional[str] = None
    subtotal: Decimal
    tax_amount: Decimal = Field(default=Decimal("0.00"))
    total_amount: Decimal
    notes: Optional[str] = None

class BillCreate(BillBase):
    """Schema for creating bill"""
    lines: List[BillLineCreate]

class BillUpdate(BaseModel):
    """Schema for updating bill"""
    bill_date: Optional[date] = None
    due_date: Optional[date] = None
    bill_number: Optional[str] = None
    reference: Optional[str] = None
    subtotal: Optional[Decimal] = None
    tax_amount: Optional[Decimal] = None
    total_amount: Optional[Decimal] = None
    notes: Optional[str] = None
    status: Optional[str] = None

class BillResponse(BillBase):
    """Schema for bill response"""
    id: int
    status: str
    balance_due: Decimal
    created_by: int
    created_at: datetime
    updated_at: datetime
    lines: List[BillLineResponse]

    class Config:
        from_attributes = True



