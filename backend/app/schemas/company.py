"""
Company Schemas - Multi-Tenant Support
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime

class CompanyBase(BaseModel):
    """Base schema for company"""
    company_name: str
    legal_name: Optional[str] = None
    tax_id: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    currency: str = Field(default="USD")
    fiscal_year_start: int = Field(default=1, description="Month number (1-12)")
    is_active: bool = Field(default=True)

class CompanyCreate(CompanyBase):
    """Schema for creating company"""
    pass

class CompanyUpdate(BaseModel):
    """Schema for updating company"""
    company_name: Optional[str] = None
    legal_name: Optional[str] = None
    tax_id: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    currency: Optional[str] = None
    fiscal_year_start: Optional[int] = None
    is_active: Optional[bool] = None

class CompanyResponse(CompanyBase):
    """Schema for company response"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True



