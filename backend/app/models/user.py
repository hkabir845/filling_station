"""
User and Authentication Models
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from enum import Enum

from app.models.base import BaseModel


class UserRole(str, Enum):
    """User roles for role-based access control"""
    ADMIN = "admin"
    ACCOUNTANT = "accountant"
    CASHIER = "cashier"
    WORKER = "worker"  # No ERP access, only payroll view


class User(BaseModel):
    """
    User model for authentication and authorization
    """
    __tablename__ = "users"
    
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(SQLEnum(UserRole), nullable=False, default=UserRole.CASHIER)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=True)
    employee_id = Column(Integer, ForeignKey("employee.id"), nullable=True)
    
    # Relationships
    company = relationship("Company", back_populates="users")
    employee = relationship("Employee", back_populates="user", uselist=False)
    
    def __repr__(self):
        return f"<User(username={self.username}, role={self.role})>"

















