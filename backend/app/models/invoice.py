"""
Invoice Models (QuickBooks Style)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Date, Enum as SQLEnum, Text
from sqlalchemy.orm import relationship
from enum import Enum
from decimal import Decimal
from datetime import date

from app.models.base import BaseModel


class InvoiceStatus(str, Enum):
    """Invoice status"""
    DRAFT = "draft"
    SENT = "sent"
    PAID = "paid"
    PARTIALLY_PAID = "partially_paid"
    OVERDUE = "overdue"
    VOID = "void"


class InvoiceSource(str, Enum):
    """Source of invoice creation"""
    MANUAL = "manual"
    POS_FUEL = "pos_fuel"
    POS_GENERAL = "pos_general"
    POS_MIXED = "pos_mixed"


class Invoice(BaseModel):
    """
    Sales Invoice model
    """
    __tablename__ = "invoice"
    
    # Basic Info
    invoice_number = Column(String(50), unique=True, nullable=False, index=True)
    invoice_date = Column(Date, default=date.today, nullable=False)
    due_date = Column(Date, nullable=True)
    status = Column(SQLEnum(InvoiceStatus), default=InvoiceStatus.DRAFT, nullable=False)
    source = Column(SQLEnum(InvoiceSource), default=InvoiceSource.MANUAL, nullable=False)
    pos_receipt_number = Column(String(50), nullable=True, unique=True, index=True)
    pos_session_id = Column(Integer, ForeignKey("shift_sessions.id"), nullable=True)
    
    # Customer
    customer_id = Column(Integer, ForeignKey("customer.id"), nullable=False)
    
    # Amounts
    subtotal = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    tax_amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    discount_amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    total_amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    amount_paid = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    balance_due = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Payment Terms
    payment_terms = Column(String(50), nullable=True)
    
    # Notes
    memo = Column(Text, nullable=True)
    customer_message = Column(Text, nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company", back_populates="invoices")
    customer = relationship("Customer", back_populates="invoices")
    line_items = relationship("InvoiceLineItem", back_populates="invoice", cascade="all, delete-orphan")
    payment_allocations = relationship("PaymentAllocation", foreign_keys="PaymentAllocation.invoice_id", back_populates="invoice")
    shift_session = relationship("ShiftSession", back_populates="invoices", foreign_keys=[pos_session_id])
    
    def __repr__(self):
        return f"<Invoice(number={self.invoice_number}, total={self.total_amount}, status={self.status})>"


class InvoiceLineItem(BaseModel):
    """
    Invoice line items
    """
    __tablename__ = "invoice_line_item"
    
    # Line Item Info
    line_number = Column(Integer, nullable=False)
    description = Column(Text, nullable=True)
    
    # Item
    item_id = Column(Integer, ForeignKey("item.id"), nullable=True)
    
    # Quantity & Price
    quantity = Column(Numeric(15, 2), default=Decimal("1.00"), nullable=False)
    unit_price = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    discount_percent = Column(Numeric(5, 2), default=Decimal("0.00"), nullable=False)
    
    # Amounts
    amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    tax_amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Foreign Keys
    invoice_id = Column(Integer, ForeignKey("invoice.id"), nullable=False)
    
    # Relationships
    invoice = relationship("Invoice", back_populates="line_items")
    item = relationship("Item")
    
    def __repr__(self):
        return f"<InvoiceLineItem(invoice={self.invoice_id}, line={self.line_number})>"

















