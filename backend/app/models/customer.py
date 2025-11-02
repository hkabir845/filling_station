"""
Customer Model (QuickBooks Style)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Text, Boolean, Date
from sqlalchemy.orm import relationship
from decimal import Decimal
from datetime import date

from app.models.base import BaseModel


class Customer(BaseModel):
    """
    Customer model with QuickBooks-style opening balances
    """
    __tablename__ = "customer"
    
    # Basic Info
    customer_number = Column(String(50), unique=True, nullable=False, index=True)
    company_name = Column(String(200), nullable=True)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    display_name = Column(String(200), nullable=False, index=True)
    
    # Contact Info
    email = Column(String(100), nullable=True)
    phone = Column(String(20), nullable=True)
    mobile = Column(String(20), nullable=True)
    fax = Column(String(20), nullable=True)
    website = Column(String(200), nullable=True)
    
    # Address - Billing
    billing_address_line1 = Column(String(200), nullable=True)
    billing_address_line2 = Column(String(200), nullable=True)
    billing_city = Column(String(100), nullable=True)
    billing_state = Column(String(100), nullable=True)
    billing_postal_code = Column(String(20), nullable=True)
    billing_country = Column(String(100), nullable=True)
    
    # Address - Shipping
    shipping_address_line1 = Column(String(200), nullable=True)
    shipping_address_line2 = Column(String(200), nullable=True)
    shipping_city = Column(String(100), nullable=True)
    shipping_state = Column(String(100), nullable=True)
    shipping_postal_code = Column(String(20), nullable=True)
    shipping_country = Column(String(100), nullable=True)
    
    # Financial Info with QuickBooks-style opening balance
    opening_balance = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    opening_balance_date = Column(Date, default=date.today, nullable=True)
    current_balance = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    credit_limit = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=True)
    
    # Terms and Settings
    payment_terms = Column(String(50), nullable=True)  # Net 15, Net 30, Due on Receipt, etc.
    preferred_payment_method = Column(String(50), nullable=True)
    
    # Tax
    tax_id = Column(String(50), nullable=True)  # Tax/VAT ID
    is_tax_exempt = Column(Boolean, default=False, nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company", back_populates="customers")
    invoices = relationship("Invoice", back_populates="customer")
    payments = relationship("Payment", back_populates="customer")
    nozzle_sales = relationship("NozzleSale", back_populates="customer")
    
    def __repr__(self):
        return f"<Customer(number={self.customer_number}, name={self.display_name}, balance={self.current_balance})>"
