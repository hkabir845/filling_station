"""
Employee Model with Payroll
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Date, Enum as SQLEnum, Text
from sqlalchemy.orm import relationship
from enum import Enum
from decimal import Decimal
from datetime import date

from app.models.base import BaseModel


class EmployeeType(str, Enum):
    """Employee types"""
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    TEMPORARY = "temporary"


class Employee(BaseModel):
    """
    Employee model with payroll information
    """
    __tablename__ = "employee"
    
    # Basic Info
    employee_number = Column(String(50), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    middle_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=False)
    display_name = Column(String(200), nullable=False, index=True)
    
    # Contact Info
    email = Column(String(100), nullable=True)
    phone = Column(String(20), nullable=True)
    mobile = Column(String(20), nullable=True)
    
    # Address
    address_line1 = Column(String(200), nullable=True)
    address_line2 = Column(String(200), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(50), nullable=True)
    postal_code = Column(String(20), nullable=True)
    country = Column(String(50), nullable=True)
    
    # Employment Info
    employee_type = Column(SQLEnum(EmployeeType), default=EmployeeType.FULL_TIME, nullable=False)
    hire_date = Column(Date, default=date.today, nullable=False)
    termination_date = Column(Date, nullable=True)
    job_title = Column(String(100), nullable=True)
    department = Column(String(100), nullable=True)
    
    # Payroll Info
    salary = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=True)
    hourly_rate = Column(Numeric(10, 2), default=Decimal("0.00"), nullable=True)
    pay_frequency = Column(String(20), nullable=True)  # weekly, bi-weekly, monthly
    
    # Tax Info
    ssn = Column(String(20), nullable=True)  # Social Security Number (encrypted in production)
    tax_id = Column(String(50), nullable=True)
    
    # Bank Info (for direct deposit)
    bank_name = Column(String(100), nullable=True)
    bank_account_number = Column(String(50), nullable=True)
    bank_routing_number = Column(String(20), nullable=True)
    
    # Emergency Contact
    emergency_contact_name = Column(String(100), nullable=True)
    emergency_contact_phone = Column(String(20), nullable=True)
    emergency_contact_relationship = Column(String(50), nullable=True)
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company", back_populates="employees")
    user = relationship("User", back_populates="employee", uselist=False)
    paychecks = relationship("Paycheck", back_populates="employee")
    
    def __repr__(self):
        return f"<Employee(number={self.employee_number}, name={self.display_name})>"

















