"""
Fund Transfer Schemas - QuickBooks Style
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
from decimal import Decimal


class FundTransferBase(BaseModel):
    """Base schema for fund transfer"""
    transfer_date: date = Field(default_factory=date.today)
    from_account_id: int
    to_account_id: int
    amount: Decimal = Field(gt=0, description="Transfer amount must be greater than 0")
    memo: Optional[str] = None


class FundTransferCreate(FundTransferBase):
    """Schema for creating fund transfer"""
    pass


class FundTransferUpdate(BaseModel):
    """Schema for updating fund transfer"""
    transfer_date: Optional[date] = None
    from_account_id: Optional[int] = None
    to_account_id: Optional[int] = None
    amount: Optional[Decimal] = None
    memo: Optional[str] = None
    is_posted: Optional[bool] = None


class FundTransferResponse(FundTransferBase):
    """Schema for fund transfer response"""
    id: int
    transfer_number: str
    is_posted: bool
    journal_entry_id: Optional[int] = None
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    # Account details
    from_account_name: Optional[str] = None
    to_account_name: Optional[str] = None
    from_account_number: Optional[str] = None
    to_account_number: Optional[str] = None
    
    class Config:
        from_attributes = True
