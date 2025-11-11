"""
Bill (Purchase) Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal

class BillLineBase(BaseModel):
    """Base schema for bill line"""
    line_number: int
    description: Optional[str] = None
    item_id: Optional[int] = None
    expense_account_id: Optional[int] = None
    quantity: Decimal = Field(default=Decimal("1.00"))
    unit_cost: Decimal = Field(default=Decimal("0.00"))
    amount: Decimal = Field(default=Decimal("0.00"))
    tax_amount: Decimal = Field(default=Decimal("0.00"))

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
    vendor_reference: Optional[str] = None
    memo: Optional[str] = None
    subtotal: Decimal = Field(default=Decimal("0.00"))
    tax_amount: Decimal = Field(default=Decimal("0.00"))
    total_amount: Decimal = Field(default=Decimal("0.00"))

class BillCreate(BillBase):
    """Schema for creating bill"""
    lines: List[BillLineCreate]

class BillUpdate(BaseModel):
    """Schema for updating bill"""
    vendor_id: Optional[int] = None
    bill_date: Optional[date] = None
    due_date: Optional[date] = None
    vendor_reference: Optional[str] = None
    memo: Optional[str] = None
    subtotal: Optional[Decimal] = None
    tax_amount: Optional[Decimal] = None
    total_amount: Optional[Decimal] = None
    status: Optional[str] = None
    lines: Optional[List[BillLineCreate]] = None

class BillResponse(BillBase):
    """Schema for bill response"""
    id: int
    bill_number: str
    status: str
    amount_paid: Decimal
    balance_due: Decimal
    vendor_name: Optional[str] = None
    vendor_number: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    lines: List[BillLineResponse] = []

    class Config:
        from_attributes = True





