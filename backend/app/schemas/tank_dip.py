"""
Tank Dip Reading Schemas
For stock reconciliation and gain/loss calculation
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal

class TankDipBase(BaseModel):
    """Base schema for tank dip reading"""
    tank_id: int
    measured_quantity: Decimal = Field(..., description="Actual measured stock in liters")
    reading_date: datetime = Field(default_factory=datetime.now, description="Date and time of measurement")
    shift_session_id: Optional[int] = Field(None, description="Link to shift if done at shift end")
    recorded_by: int = Field(..., description="User ID who recorded the dip")
    notes: Optional[str] = None

class TankDipCreate(TankDipBase):
    """Schema for creating tank dip reading"""
    pass

class TankDipUpdate(BaseModel):
    """Schema for updating tank dip reading"""
    measured_quantity: Optional[Decimal] = None
    reading_date: Optional[datetime] = None
    notes: Optional[str] = None

class TankDipResponse(TankDipBase):
    """Schema for tank dip response with calculations"""
    id: int
    system_quantity: Decimal = Field(..., description="System stock before dip")
    variance_quantity: Decimal = Field(..., description="Difference (+ = gain, - = loss)")
    variance_value: Decimal = Field(..., description="Variance × product price")
    variance_type: str = Field(..., description="GAIN or LOSS")
    adjustment_posted: bool = Field(default=False, description="GL entry posted")
    journal_entry_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class TankDipWithDetails(TankDipResponse):
    """Extended tank dip response with related info"""
    tank_name: str
    product_name: str
    station_name: str
    recorded_by_name: str
    shift_name: Optional[str] = None














