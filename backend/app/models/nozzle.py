"""
Nozzle Model (Fuel Nozzle/Gun) and Nozzle Sales
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, DateTime, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from enum import Enum
from decimal import Decimal
from datetime import datetime

from app.models.base import BaseModel


class Nozzle(BaseModel):
    """
    Nozzle model (Fuel Nozzle/Gun)
    This is the main interface for cashier sales
    """
    __tablename__ = "nozzle"
    
    # Basic Info
    nozzle_number = Column(String(50), nullable=False, unique=True, index=True)  # NOZ-01, NOZ-02, etc.
    nozzle_name = Column(String(100), nullable=False)
    
    # Relationships to hierarchy
    meter_id = Column(Integer, ForeignKey("meter.id"), nullable=False)
    tank_id = Column(Integer, ForeignKey("tank.id"), nullable=False)  # Direct link to tank (and thus product)
    
    # Color code (for UI display)
    color_code = Column(String(7), nullable=True)  # Hex color like #FF5733
    
    # Status
    is_operational = Column(String(1), default="Y", nullable=False)  # Y/N
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    meter = relationship("Meter", back_populates="nozzles")
    tank = relationship("Tank", back_populates="nozzles")
    company = relationship("Company")
    sales = relationship("NozzleSale", back_populates="nozzle")
    readings = relationship("MeterReading", back_populates="nozzle")
    
    def __repr__(self):
        return f"<Nozzle(number={self.nozzle_number}, tank={self.tank_id})>"


class NozzleSale(BaseModel):
    """
    Nozzle Sale model - Cashier transactions
    This creates invoices in the QuickBooks system
    """
    __tablename__ = "nozzle_sale"
    
    # Basic Info
    sale_number = Column(String(50), unique=True, nullable=False, index=True)
    sale_datetime = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Nozzle & Product
    nozzle_id = Column(Integer, ForeignKey("nozzle.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("item.id"), nullable=False)
    
    # Quantity & Price
    quantity = Column(Numeric(15, 2), nullable=False)  # Liters
    unit_price = Column(Numeric(15, 2), nullable=False)  # Price per liter
    
    # Amount
    subtotal = Column(Numeric(15, 2), nullable=False)
    tax_amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    total_amount = Column(Numeric(15, 2), nullable=False)
    
    # Customer
    customer_id = Column(Integer, ForeignKey("customer.id"), nullable=True)  # Can be null for walk-in
    
    # Payment
    payment_method = Column(String(50), nullable=False)  # cash, card, etc.
    
    # Meter Reading
    meter_reading_before = Column(Numeric(15, 2), nullable=True)
    meter_reading_after = Column(Numeric(15, 2), nullable=True)
    
    # Invoice (created from this sale)
    invoice_id = Column(Integer, ForeignKey("invoice.id"), nullable=True)
    
    # Cashier
    cashier_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Shift Session (NEW: for 24-hour operation)
    shift_session_id = Column(Integer, ForeignKey("shift_sessions.id"), nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    nozzle = relationship("Nozzle", back_populates="sales")
    product = relationship("Item")
    customer = relationship("Customer", back_populates="nozzle_sales")
    invoice = relationship("Invoice")
    cashier = relationship("User")
    company = relationship("Company")
    shift_session = relationship("ShiftSession", back_populates="sales")
    
    def __repr__(self):
        return f"<NozzleSale(number={self.sale_number}, nozzle={self.nozzle_id}, qty={self.quantity}L, total={self.total_amount})>"




