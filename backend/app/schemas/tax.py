"""
Tax Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal

class TaxBase(BaseModel):
    """Base schema for tax"""
    tax_name: str
    tax_rate: Decimal = Field(..., description="Tax rate as percentage")
    tax_type: str = Field(default="SALES", description="SALES, PURCHASE, VAT, etc.")
    is_active: bool = Field(default=True)

class TaxCreate(TaxBase):
    """Schema for creating tax"""
    pass

class TaxUpdate(BaseModel):
    """Schema for updating tax"""
    tax_name: Optional[str] = None
    tax_rate: Optional[Decimal] = None
    tax_type: Optional[str] = None
    is_active: Optional[bool] = None

class TaxResponse(TaxBase):
    """Schema for tax response"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True














