"""
Vendor Schemas
"""
from pydantic import BaseModel, EmailStr
from typing import Optional
from decimal import Decimal
from datetime import date


class VendorBase(BaseModel):
    """Base vendor schema"""
    company_name: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    display_name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


class VendorCreate(VendorBase):
    """Create vendor schema"""
    opening_balance: Optional[Decimal] = Decimal("0.00")
    opening_balance_date: Optional[date] = None


class VendorUpdate(BaseModel):
    """Update vendor schema"""
    company_name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    display_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None
    opening_balance: Optional[Decimal] = None
    opening_balance_date: Optional[date] = None


class VendorResponse(VendorBase):
    """Vendor response schema"""
    id: int
    vendor_number: str
    opening_balance: Decimal
    opening_balance_date: Optional[date] = None
    current_balance: Decimal
    is_active: bool
    
    class Config:
        from_attributes = True








