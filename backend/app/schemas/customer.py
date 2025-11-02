"""
Customer Schemas
"""
from pydantic import BaseModel, EmailStr
from typing import Optional
from decimal import Decimal


class CustomerBase(BaseModel):
    """Base customer schema"""
    company_name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    display_name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


class CustomerCreate(CustomerBase):
    """Create customer schema"""
    company_id: int
    opening_balance: Optional[Decimal] = Decimal("0.00")


class CustomerUpdate(BaseModel):
    """Update customer schema"""
    company_name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    display_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


class CustomerResponse(CustomerBase):
    """Customer response schema"""
    id: int
    customer_number: str
    current_balance: Decimal
    
    class Config:
        from_attributes = True






