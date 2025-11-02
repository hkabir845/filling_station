"""
Vendor Schemas
"""
from pydantic import BaseModel, EmailStr
from typing import Optional
from decimal import Decimal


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
    company_id: int
    opening_balance: Optional[Decimal] = Decimal("0.00")


class VendorUpdate(BaseModel):
    """Update vendor schema"""
    company_name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    display_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


class VendorResponse(VendorBase):
    """Vendor response schema"""
    id: int
    vendor_number: str
    current_balance: Decimal
    
    class Config:
        from_attributes = True






