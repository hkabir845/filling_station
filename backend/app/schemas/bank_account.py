"""
Bank Account Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
from decimal import Decimal

class BankAccountBase(BaseModel):
    """Base schema for bank account"""
    account_name: str
    account_number: str
    bank_name: str
    branch: Optional[str] = None
    account_type: str = Field(default="CHECKING", description="CHECKING, SAVINGS, CREDIT_CARD")
    currency: str = Field(default="USD")
    opening_balance: Decimal = Field(default=Decimal("0.00"))
    opening_balance_date: Optional[date] = Field(default=None, description="As of date for opening balance")
    is_active: bool = Field(default=True)

class BankAccountCreate(BankAccountBase):
    """Schema for creating bank account"""
    pass

class BankAccountUpdate(BaseModel):
    """Schema for updating bank account"""
    account_name: Optional[str] = None
    account_number: Optional[str] = None
    bank_name: Optional[str] = None
    branch: Optional[str] = None
    account_type: Optional[str] = None
    currency: Optional[str] = None
    opening_balance: Optional[Decimal] = None
    opening_balance_date: Optional[date] = None
    is_active: Optional[bool] = None

class BankAccountResponse(BankAccountBase):
    """Schema for bank account response"""
    id: int
    current_balance: Decimal
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True














