"""
Employee Schemas
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime, date
from decimal import Decimal

class EmployeeBase(BaseModel):
    """Base schema for employee"""
    employee_code: str = Field(..., description="Unique employee code")
    first_name: str
    last_name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    hire_date: Optional[date] = None
    job_title: Optional[str] = None
    department: Optional[str] = None
    salary: Optional[Decimal] = None
    is_active: bool = Field(default=True)

class EmployeeCreate(EmployeeBase):
    """Schema for creating employee"""
    pass

class EmployeeUpdate(BaseModel):
    """Schema for updating employee"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    hire_date: Optional[date] = None
    job_title: Optional[str] = None
    department: Optional[str] = None
    salary: Optional[Decimal] = None
    is_active: Optional[bool] = None

class EmployeeResponse(EmployeeBase):
    """Schema for employee response"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True



