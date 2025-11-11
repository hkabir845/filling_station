"""
Bill Models (QuickBooks Style - Vendor Bills)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Date, Enum as SQLEnum, Text
from sqlalchemy.orm import relationship
from enum import Enum
from decimal import Decimal
from datetime import date

from app.models.base import BaseModel


class BillStatus(str, Enum):
    """Bill status"""
    DRAFT = "draft"
    OPEN = "open"
    PAID = "paid"
    PARTIALLY_PAID = "partially_paid"
    OVERDUE = "overdue"
    VOID = "void"


class Bill(BaseModel):
    """
    Vendor Bill model (Accounts Payable)
    """
    __tablename__ = "bill"
    
    # Basic Info
    bill_number = Column(String(50), unique=True, nullable=False, index=True)
    vendor_reference = Column(String(50), nullable=True)  # Vendor's invoice number
    bill_date = Column(Date, default=date.today, nullable=False)
    due_date = Column(Date, nullable=True)
    status = Column(SQLEnum(BillStatus), default=BillStatus.DRAFT, nullable=False)
    
    # Vendor
    vendor_id = Column(Integer, ForeignKey("vendor.id"), nullable=False)
    
    # Amounts
    subtotal = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    tax_amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    total_amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    amount_paid = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    balance_due = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Notes
    memo = Column(Text, nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company", back_populates="bills")
    vendor = relationship("Vendor", back_populates="bills")
    line_items = relationship("BillLineItem", back_populates="bill", cascade="all, delete-orphan")
    payment_allocations = relationship("PaymentAllocation", foreign_keys="PaymentAllocation.bill_id", back_populates="bill")
    
    def __repr__(self):
        return f"<Bill(number={self.bill_number}, total={self.total_amount}, status={self.status})>"


class BillLineItem(BaseModel):
    """
    Bill line items
    """
    __tablename__ = "bill_line_item"
    
    # Line Item Info
    line_number = Column(Integer, nullable=False)
    description = Column(Text, nullable=True)
    
    # Item
    item_id = Column(Integer, ForeignKey("item.id"), nullable=True)
    
    # Account (for expenses not related to items)
    expense_account_id = Column(Integer, ForeignKey("chart_of_accounts.id"), nullable=True)
    
    # Quantity & Price
    quantity = Column(Numeric(15, 2), default=Decimal("1.00"), nullable=False)
    unit_cost = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Amounts
    amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    tax_amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Foreign Keys
    bill_id = Column(Integer, ForeignKey("bill.id"), nullable=False)
    
    # Relationships
    bill = relationship("Bill", back_populates="line_items")
    item = relationship("Item")
    expense_account = relationship("ChartOfAccount")
    
    def __repr__(self):
        return f"<BillLineItem(bill={self.bill_id}, line={self.line_number})>"

