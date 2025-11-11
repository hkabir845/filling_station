"""
Shift Management Schemas
Supports 24-hour operation with multiple cashiers
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, time
from decimal import Decimal

# ============ Shift Template ============
class ShiftTemplateBase(BaseModel):
    """Base schema for shift template"""
    name: str = Field(..., description="Shift name (e.g., Morning, Evening, Night)")
    start_time: time = Field(..., description="Shift start time")
    end_time: time = Field(..., description="Shift end time")
    is_cross_midnight: bool = Field(default=False, description="True if shift crosses midnight")
    is_active: bool = Field(default=True, description="Template active status")

class ShiftTemplateCreate(ShiftTemplateBase):
    """Schema for creating shift template"""
    pass

class ShiftTemplateUpdate(BaseModel):
    """Schema for updating shift template"""
    name: Optional[str] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    is_cross_midnight: Optional[bool] = None
    is_active: Optional[bool] = None

class ShiftTemplateResponse(ShiftTemplateBase):
    """Schema for shift template response"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ============ Shift (Daily Instance) ============
class ShiftBase(BaseModel):
    """Base schema for daily shift"""
    shift_template_id: int
    station_id: int
    shift_date: datetime = Field(..., description="Date of the shift")
    actual_start_time: Optional[datetime] = None
    actual_end_time: Optional[datetime] = None
    status: str = Field(default="SCHEDULED", description="SCHEDULED, ACTIVE, CLOSED")

class ShiftCreate(ShiftBase):
    """Schema for creating daily shift"""
    pass

class ShiftUpdate(BaseModel):
    """Schema for updating daily shift"""
    actual_start_time: Optional[datetime] = None
    actual_end_time: Optional[datetime] = None
    status: Optional[str] = None

class ShiftResponse(ShiftBase):
    """Schema for shift response"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ============ Shift Session (Cashier) ============
class ShiftSessionBase(BaseModel):
    """Base schema for cashier shift session"""
    shift_id: int
    cashier_id: int
    station_id: int
    opening_cash: Optional[Decimal] = Field(default=Decimal("0.00"), description="Opening cash in drawer")
    session_status: str = Field(default="OPEN", description="OPEN, CLOSED, FORCE_CLOSED")

class ShiftSessionCreate(ShiftSessionBase):
    """Schema for opening shift session"""
    pass

class ShiftSessionClose(BaseModel):
    """Schema for closing shift session"""
    closing_cash: Decimal = Field(..., description="Cash counted at shift end")
    notes: Optional[str] = None

class ShiftSessionUpdate(BaseModel):
    """Schema for updating shift session"""
    closing_cash: Optional[Decimal] = None
    session_status: Optional[str] = None
    closed_at: Optional[datetime] = None
    closed_by: Optional[int] = None
    notes: Optional[str] = None

class ShiftSessionResponse(ShiftSessionBase):
    """Schema for shift session response"""
    id: int
    opened_at: datetime
    closed_at: Optional[datetime] = None
    closed_by: Optional[int] = None
    closing_cash: Optional[Decimal] = None
    cash_variance: Optional[Decimal] = None
    total_sales: Optional[Decimal] = None
    total_cash_sales: Optional[Decimal] = None
    total_non_cash_sales: Optional[Decimal] = None
    total_liters: Optional[Decimal] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ============ Shift Report ============
class ShiftReport(BaseModel):
    """Comprehensive shift closure report"""
    session_id: int
    shift_date: datetime
    cashier_name: str
    station_name: str
    opened_at: datetime
    closed_at: Optional[datetime]
    opening_cash: Decimal
    closing_cash: Optional[Decimal]
    cash_variance: Optional[Decimal]
    total_sales: Decimal
    total_cash_sales: Decimal
    total_non_cash_sales: Decimal
    total_liters: Decimal
    sales_by_product: list
    sales_by_nozzle: list
    meter_readings: list
    tank_dips: Optional[list] = None














