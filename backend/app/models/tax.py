"""
Tax Models (QuickBooks Style)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Enum as SQLEnum
from sqlalchemy.orm import relationship
from enum import Enum
from decimal import Decimal

from app.models.base import BaseModel


class TaxCode(BaseModel):
    """
    Tax Code model
    """
    __tablename__ = "tax_code"
    
    # Basic Info
    code = Column(String(20), nullable=False, unique=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(String(500), nullable=True)
    
    # Tax Type
    tax_type = Column(String(50), nullable=True)  # Sales Tax, VAT, GST, etc.
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company")
    tax_rates = relationship("TaxRate", back_populates="tax_code")
    
    def __repr__(self):
        return f"<TaxCode(code={self.code}, name={self.name})>"


class TaxRate(BaseModel):
    """
    Tax Rate model
    """
    __tablename__ = "tax_rate"
    
    # Basic Info
    name = Column(String(100), nullable=False)
    rate = Column(Numeric(5, 2), nullable=False)  # Percentage (e.g., 8.50 for 8.5%)
    
    # Tax Authority
    tax_agency = Column(String(200), nullable=True)
    
    # Foreign Keys
    tax_code_id = Column(Integer, ForeignKey("tax_code.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    tax_code = relationship("TaxCode", back_populates="tax_rates")
    company = relationship("Company")
    
    def __repr__(self):
        return f"<TaxRate(name={self.name}, rate={self.rate}%)>"

















