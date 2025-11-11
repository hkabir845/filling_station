"""
Company/Organization Model (Multi-tenant support)
"""
from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.models.base import BaseModel


class Company(BaseModel):
    """
    Company/Organization model for multi-tenant support
    """
    __tablename__ = "company"
    
    name = Column(String(200), nullable=False, index=True)
    legal_name = Column(String(200), nullable=True)
    tax_id = Column(String(50), nullable=True)
    email = Column(String(100), nullable=True)
    phone = Column(String(20), nullable=True)
    website = Column(String(100), nullable=True)
    
    # Multi-tenant subdomain (for subdomain-based routing)
    subdomain = Column(String(100), unique=True, nullable=True, index=True)
    
    # Custom domain (for domain-based SaaS)
    custom_domain = Column(String(255), unique=True, nullable=True, index=True)
    domain_status = Column(String(20), default="pending", nullable=False)  # pending, verified, active, failed
    domain_verified_at = Column(DateTime, nullable=True)
    
    # Address
    address_line1 = Column(String(200), nullable=True)
    address_line2 = Column(String(200), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(50), nullable=True)
    postal_code = Column(String(20), nullable=True)
    country = Column(String(50), nullable=True)
    
    # Business Settings
    currency = Column(String(3), default="USD", nullable=False)
    fiscal_year_start = Column(String(5), default="01-01", nullable=False)  # MM-DD
    timezone = Column(String(50), default="UTC", nullable=False)
    
    # Logo
    logo_url = Column(String(500), nullable=True)
    
    # Additional Info
    description = Column(Text, nullable=True)
    
    # Relationships
    users = relationship("User", back_populates="company")
    stations = relationship("Station", back_populates="company")
    customers = relationship("Customer", back_populates="company")
    vendors = relationship("Vendor", back_populates="company")
    employees = relationship("Employee", back_populates="company")
    chart_of_accounts = relationship("ChartOfAccount", back_populates="company")
    invoices = relationship("Invoice", back_populates="company")
    bills = relationship("Bill", back_populates="company")
    bank_accounts = relationship("BankAccount", back_populates="company")
    subscription = relationship("Subscription", back_populates="company", uselist=False)
    
    def __repr__(self):
        return f"<Company(name={self.name})>"




