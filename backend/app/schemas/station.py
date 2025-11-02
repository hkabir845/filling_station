"""
Station Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class StationBase(BaseModel):
    """Base schema for station"""
    station_number: str = Field(..., description="Auto-generated station number")
    station_name: str
    address_line1: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    phone: Optional[str] = None
    manager_name: Optional[str] = None
    is_active: bool = Field(default=True)

class StationCreate(BaseModel):
    """Schema for creating station (number auto-generated)"""
    station_name: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    phone: Optional[str] = None
    manager_name: Optional[str] = None

class StationUpdate(BaseModel):
    """Schema for updating station"""
    station_name: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    phone: Optional[str] = None
    manager_name: Optional[str] = None
    is_active: Optional[bool] = None

class StationResponse(StationBase):
    """Schema for station response"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

