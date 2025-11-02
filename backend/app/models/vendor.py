"""
Vendor Model (QuickBooks Style)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Text, Boolean, Date
from sqlalchemy.orm import relationship
from decimal import Decimal
from datetime import date

from app.models.base import BaseModel


class Vendor(BaseModel):
    """
    Vendor model with QuickBooks-style opening balances
    """
    __tablename__ = "vendor"
    
    # Basic Info
    vendor_number = Column(String(50), unique=True, nullable=False, index=True)
    company_name = Column(String(200), nullable=False, index=True)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    display_name = Column(String(200), nullable=False, index=True)
    
    # Contact Info
    email = Column(String(100), nullable=True)
    phone = Column(String(20), nullable=True)
    mobile = Column(String(20), nullable=True)
    fax = Column(String(20), nullable=True)
    website = Column(String(200), nullable=True)
    
    # Address
    address_line1 = Column(String(200), nullable=True)
    address_line2 = Column(String(200), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    postal_code = Column(String(20), nullable=True)
    country = Column(String(100), nullable=True)
    
    # Financial Info with QuickBooks-style opening balance
    opening_balance = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    opening_balance_date = Column(Date, default=date.today, nullable=True)
    current_balance = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Terms and Settings
    payment_terms = Column(String(50), nullable=True)  # Net 15, Net 30, etc.
    account_number = Column(String(50), nullable=True)  # Vendor's account number for this company
    
    # Tax
    tax_id = Column(String(50), nullable=True)  # Vendor's Tax/EIN number
    is_1099_vendor = Column(Boolean, default=False, nullable=False)  # For US tax reporting
    
    # Banking Info (for electronic payments)
    bank_name = Column(String(200), nullable=True)
    bank_account_number = Column(String(50), nullable=True)
    bank_routing_number = Column(String(50), nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company", back_populates="vendors")
    bills = relationship("Bill", back_populates="vendor")
    payments = relationship("Payment", back_populates="vendor")
    
    def __repr__(self):
        return f"<Vendor(number={self.vendor_number}, name={self.display_name}, balance={self.current_balance})>"
