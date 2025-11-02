"""
Payment Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
from decimal import Decimal

class PaymentBase(BaseModel):
    """Base schema for payment"""
    payment_date: date = Field(default_factory=date.today)
    payment_type: str = Field(..., description="CUSTOMER_PAYMENT, VENDOR_PAYMENT")
    entity_id: int = Field(..., description="Customer or Vendor ID")
    amount: Decimal
    payment_method: str = Field(default="CASH", description="CASH, CARD, BANK_TRANSFER, CHECK")
    reference: Optional[str] = None
    bank_account_id: Optional[int] = None
    notes: Optional[str] = None

class PaymentCreate(PaymentBase):
    """Schema for creating payment"""
    pass

class PaymentUpdate(BaseModel):
    """Schema for updating payment"""
    payment_date: Optional[date] = None
    amount: Optional[Decimal] = None
    payment_method: Optional[str] = None
    reference: Optional[str] = None
    bank_account_id: Optional[int] = None
    notes: Optional[str] = None

class PaymentResponse(PaymentBase):
    """Schema for payment response"""
    id: int
    created_by: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True



