"""
Island Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class IslandBase(BaseModel):
    """Base schema for island"""
    island_code: str = Field(..., description="Auto-generated island code")
    island_name: str
    station_id: int
    is_active: bool = Field(default=True)

class IslandCreate(BaseModel):
    """Schema for creating island (code auto-generated)"""
    island_name: str
    station_id: int
    is_active: bool = Field(default=True)

class IslandUpdate(BaseModel):
    """Schema for updating island"""
    island_name: Optional[str] = None
    station_id: Optional[int] = None
    is_active: Optional[bool] = None

class IslandResponse(IslandBase):
    """Schema for island response"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True














