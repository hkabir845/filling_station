"""
Chart of Accounts Schemas - QuickBooks Style
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
from decimal import Decimal
from app.models.chart_of_accounts import AccountType, AccountSubType

class ChartOfAccountBase(BaseModel):
    """Base schema for chart of accounts"""
    account_code: str = Field(..., description="Unique account code")
    account_name: str = Field(..., description="Account name")
    account_type: AccountType
    account_sub_type: AccountSubType
    description: Optional[str] = None
    parent_account_id: Optional[int] = Field(None, description="For sub-accounts")
    is_active: bool = Field(default=True)
    opening_balance: Decimal = Field(default=Decimal("0.00"))
    opening_balance_date: Optional[date] = Field(default=None, description="As of date for opening balance")

class ChartOfAccountCreate(ChartOfAccountBase):
    """Schema for creating account"""
    pass

class ChartOfAccountUpdate(BaseModel):
    """Schema for updating account"""
    account_code: Optional[str] = None
    account_name: Optional[str] = None
    account_type: Optional[AccountType] = None
    account_sub_type: Optional[AccountSubType] = None
    description: Optional[str] = None
    parent_account_id: Optional[int] = None
    is_active: Optional[bool] = None
    opening_balance: Optional[Decimal] = None
    opening_balance_date: Optional[date] = None

class ChartOfAccountResponse(ChartOfAccountBase):
    """Schema for account response"""
    id: int
    current_balance: Decimal
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True





