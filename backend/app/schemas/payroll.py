"""
Payroll Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
from decimal import Decimal

class PayrollBase(BaseModel):
    """Base schema for payroll"""
    employee_id: int
    pay_period_start: date
    pay_period_end: date
    basic_salary: Decimal
    allowances: Optional[Decimal] = Field(default=Decimal("0.00"))
    deductions: Optional[Decimal] = Field(default=Decimal("0.00"))
    net_pay: Decimal
    payment_date: Optional[date] = None
    payment_method: str = Field(default="BANK_TRANSFER")
    status: str = Field(default="PENDING", description="PENDING, PAID, CANCELLED")

class PayrollCreate(PayrollBase):
    """Schema for creating payroll"""
    pass

class PayrollUpdate(BaseModel):
    """Schema for updating payroll"""
    basic_salary: Optional[Decimal] = None
    allowances: Optional[Decimal] = None
    deductions: Optional[Decimal] = None
    net_pay: Optional[Decimal] = None
    payment_date: Optional[date] = None
    payment_method: Optional[str] = None
    status: Optional[str] = None

class PayrollResponse(PayrollBase):
    """Schema for payroll response"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True














