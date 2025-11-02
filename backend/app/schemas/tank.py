"""
Tank Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal

class TankBase(BaseModel):
    """Base schema for tank"""
    tank_name: str
    station_id: int
    product_id: int = Field(..., description="Tank holds single product")
    capacity: Decimal = Field(..., description="Tank capacity in liters")
    current_stock: Decimal = Field(default=Decimal("0.00"))
    min_stock_level: Optional[Decimal] = Field(default=Decimal("1000.00"))

class TankCreate(BaseModel):
    """Schema for creating tank (tank_number auto-generated)"""
    tank_name: str
    station_id: int
    product_id: int
    capacity: Decimal
    current_stock: Decimal = Field(default=Decimal("0.00"))
    min_stock_level: Optional[Decimal] = Field(default=Decimal("1000.00"))

class TankUpdate(BaseModel):
    """Schema for updating tank"""
    tank_name: Optional[str] = None
    station_id: Optional[int] = None
    product_id: Optional[int] = None
    capacity: Optional[Decimal] = None
    current_stock: Optional[Decimal] = None
    min_stock_level: Optional[Decimal] = None

class TankResponse(BaseModel):
    """Schema for tank response"""
    id: int
    tank_number: str
    tank_name: str
    station_id: int
    station_name: Optional[str] = None
    product_id: int
    product_name: Optional[str] = None
    capacity: Decimal
    current_stock: Decimal
    reorder_level: Decimal
    unit_of_measure: str = "Liters"
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

