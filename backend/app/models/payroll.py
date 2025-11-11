"""
Payroll Models (QuickBooks Style)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Date, Enum as SQLEnum, Text
from sqlalchemy.orm import relationship
from enum import Enum
from decimal import Decimal
from datetime import date

from app.models.base import BaseModel


class Payroll(BaseModel):
    """
    Payroll Period model
    """
    __tablename__ = "payroll"
    
    # Basic Info
    payroll_number = Column(String(50), unique=True, nullable=False, index=True)
    period_start = Column(Date, nullable=False)
    period_end = Column(Date, nullable=False)
    payment_date = Column(Date, nullable=False)
    
    # Totals
    total_gross_pay = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    total_deductions = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    total_net_pay = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Status
    status = Column(String(20), default="draft", nullable=False)  # draft, processed, paid
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company")
    paychecks = relationship("Paycheck", back_populates="payroll")
    
    def __repr__(self):
        return f"<Payroll(number={self.payroll_number}, period={self.period_start} to {self.period_end})>"


class PayrollItem(BaseModel):
    """
    Payroll Item model (earnings, deductions, etc.)
    """
    __tablename__ = "payroll_item"
    
    # Basic Info
    item_name = Column(String(100), nullable=False)
    item_type = Column(String(50), nullable=False)  # earning, deduction, tax, benefit
    
    # Calculation
    calculation_type = Column(String(50), nullable=True)  # fixed, percentage, hourly
    amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=True)
    percentage = Column(Numeric(5, 2), default=Decimal("0.00"), nullable=True)
    
    # Chart of Accounts
    expense_account_id = Column(Integer, ForeignKey("chart_of_accounts.id"), nullable=True)
    liability_account_id = Column(Integer, ForeignKey("chart_of_accounts.id"), nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company")
    expense_account = relationship("ChartOfAccount", foreign_keys=[expense_account_id])
    liability_account = relationship("ChartOfAccount", foreign_keys=[liability_account_id])
    
    def __repr__(self):
        return f"<PayrollItem(name={self.item_name}, type={self.item_type})>"


class Paycheck(BaseModel):
    """
    Employee Paycheck model
    """
    __tablename__ = "paycheck"
    
    # Basic Info
    paycheck_number = Column(String(50), unique=True, nullable=False, index=True)
    
    # Employee
    employee_id = Column(Integer, ForeignKey("employee.id"), nullable=False)
    
    # Payroll Period
    payroll_id = Column(Integer, ForeignKey("payroll.id"), nullable=False)
    
    # Hours & Earnings
    regular_hours = Column(Numeric(10, 2), default=Decimal("0.00"), nullable=True)
    overtime_hours = Column(Numeric(10, 2), default=Decimal("0.00"), nullable=True)
    gross_pay = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Deductions
    federal_tax = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    state_tax = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    social_security = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    medicare = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    other_deductions = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    total_deductions = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Net Pay
    net_pay = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Notes
    memo = Column(Text, nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company")
    employee = relationship("Employee", back_populates="paychecks")
    payroll = relationship("Payroll", back_populates="paychecks")
    
    def __repr__(self):
        return f"<Paycheck(number={self.paycheck_number}, employee={self.employee_id}, net={self.net_pay})>"

















