"""
Meter Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal

class MeterBase(BaseModel):
    """Base schema for meter"""
    meter_code: str = Field(..., description="Auto-generated meter code")
    meter_name: str
    dispenser_id: int
    current_reading: Decimal = Field(default=Decimal("0.00"))
    is_active: bool = Field(default=True)

class MeterCreate(BaseModel):
    """Schema for creating meter (code auto-generated)"""
    meter_name: str
    dispenser_id: int
    current_reading: Decimal = Field(default=Decimal("0.00"))
    is_active: bool = Field(default=True)

class MeterUpdate(BaseModel):
    """Schema for updating meter"""
    meter_name: Optional[str] = None
    dispenser_id: Optional[int] = None
    current_reading: Optional[Decimal] = None
    is_active: Optional[bool] = None

class MeterReset(BaseModel):
    """Schema for resetting meter"""
    new_reading: Decimal = Field(..., description="New meter reading after reset")
    reason: str = Field(..., description="Reason for reset")

class MeterAdjust(BaseModel):
    """Schema for adjusting meter"""
    adjustment: Decimal = Field(..., description="Adjustment amount (+ or -)")
    reason: str = Field(..., description="Reason for adjustment")

class MeterResponse(MeterBase):
    """Schema for meter response"""
    id: int
    last_reset_date: Optional[datetime] = None
    last_reset_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True














