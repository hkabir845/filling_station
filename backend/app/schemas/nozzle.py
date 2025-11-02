"""
Nozzle and Nozzle Sale Schemas
"""
from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from datetime import datetime


class NozzleBase(BaseModel):
    """Base nozzle schema"""
    nozzle_name: str
    meter_id: int
    tank_id: int
    color_code: Optional[str] = None


class NozzleCreate(NozzleBase):
    """Create nozzle schema"""
    company_id: int


class NozzleUpdate(BaseModel):
    """Update nozzle schema"""
    nozzle_name: Optional[str] = None
    color_code: Optional[str] = None
    is_active: Optional[bool] = None


class NozzleResponse(NozzleBase):
    """Nozzle response schema"""
    id: int
    nozzle_number: str
    is_active: bool
    
    class Config:
        from_attributes = True


class NozzleSaleCreate(BaseModel):
    """Create nozzle sale schema"""
    nozzle_id: int
    quantity: Decimal
    customer_id: Optional[int] = None
    payment_method: str = "cash"
    reference_number: Optional[str] = None


class NozzleSaleResponse(BaseModel):
    """Nozzle sale response schema"""
    id: int
    sale_number: str
    nozzle_id: int
    quantity: Decimal
    unit_price: Decimal
    total_amount: Decimal
    tax_amount: Decimal
    grand_total: Decimal
    sale_datetime: datetime
    customer_id: Optional[int] = None
    payment_method: str
    invoice_id: Optional[int] = None
    
    class Config:
        from_attributes = True
