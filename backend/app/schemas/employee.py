"""
Employee Schemas
"""
from pydantic import BaseModel, Field, EmailStr, model_validator
from typing import Optional
from datetime import datetime, date
from decimal import Decimal

class EmployeeBase(BaseModel):
    """Base schema for employee"""
    employee_code: str = Field(..., description="Unique employee code", alias="employee_number")
    first_name: str
    last_name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    hire_date: Optional[date] = None
    job_title: Optional[str] = None
    department: Optional[str] = None
    salary: Optional[Decimal] = None
    is_active: bool = Field(default=True)

    class Config:
        populate_by_name = True

class EmployeeCreate(EmployeeBase):
    """Schema for creating employee"""
    employee_code: str = Field(..., description="Unique employee code")

    class Config:
        populate_by_name = True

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

    @model_validator(mode='before')
    @classmethod
    def map_employee_number(cls, data):
        """Map employee_number to employee_code for response"""
        if isinstance(data, dict) and 'employee_number' in data:
            data['employee_code'] = data['employee_number']
        return data

    class Config:
        from_attributes = True
        populate_by_name = True










