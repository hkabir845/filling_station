"""
Dispenser Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class DispenserBase(BaseModel):
    """Base schema for dispenser"""
    dispenser_code: str = Field(..., description="Auto-generated dispenser code")
    dispenser_name: str
    island_id: int
    is_active: bool = Field(default=True)

class DispenserCreate(BaseModel):
    """Schema for creating dispenser (code auto-generated)"""
    dispenser_name: str
    island_id: int
    is_active: bool = Field(default=True)

class DispenserUpdate(BaseModel):
    """Schema for updating dispenser"""
    dispenser_name: Optional[str] = None
    island_id: Optional[int] = None
    is_active: Optional[bool] = None

class DispenserResponse(DispenserBase):
    """Schema for dispenser response"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True














