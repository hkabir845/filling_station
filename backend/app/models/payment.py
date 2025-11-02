"""
Payment Models (QuickBooks Style)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Date, Enum as SQLEnum, Text
from sqlalchemy.orm import relationship
from enum import Enum
from decimal import Decimal
from datetime import date

from app.models.base import BaseModel


class PaymentMethod(str, Enum):
    """Payment methods"""
    CASH = "cash"
    CHECK = "check"
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    BANK_TRANSFER = "bank_transfer"
    MOBILE_PAYMENT = "mobile_payment"
    OTHER = "other"


class Payment(BaseModel):
    """
    Payment model for invoices and bills
    """
    __tablename__ = "payment"
    
    # Basic Info
    payment_number = Column(String(50), unique=True, nullable=False, index=True)
    payment_date = Column(Date, default=date.today, nullable=False)
    payment_method = Column(SQLEnum(PaymentMethod), nullable=False)
    
    # Amount
    amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Reference
    reference_number = Column(String(100), nullable=True)  # Check number, transaction ID, etc.
    
    # Customer Payment (for Invoices - Accounts Receivable)
    customer_id = Column(Integer, ForeignKey("customer.id"), nullable=True)
    invoice_id = Column(Integer, ForeignKey("invoice.id"), nullable=True)
    
    # Vendor Payment (for Bills - Accounts Payable)
    vendor_id = Column(Integer, ForeignKey("vendor.id"), nullable=True)
    bill_id = Column(Integer, ForeignKey("bill.id"), nullable=True)
    
    # Bank Account
    bank_account_id = Column(Integer, ForeignKey("bank_account.id"), nullable=True)
    
    # Notes
    memo = Column(Text, nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company")
    customer = relationship("Customer")
    vendor = relationship("Vendor")
    invoice = relationship("Invoice", back_populates="payments")
    bill = relationship("Bill", back_populates="payments")
    bank_account = relationship("BankAccount")
    
    def __repr__(self):
        return f"<Payment(number={self.payment_number}, amount={self.amount}, method={self.payment_method})>"






