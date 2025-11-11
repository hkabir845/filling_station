"""
Payment Models (QuickBooks Style)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Date, Enum as SQLEnum, Text, Boolean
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
    ACH = "ach"
    WIRE_TRANSFER = "wire_transfer"
    MOBILE_PAYMENT = "mobile_payment"
    OTHER = "other"


class PaymentType(str, Enum):
    """Payment types"""
    CUSTOMER_PAYMENT = "customer_payment"  # Payment Received (AR)
    VENDOR_PAYMENT = "vendor_payment"      # Payment Made (AP)


class DepositStatus(str, Enum):
    """Deposit status for customer payments"""
    UNDEPOSITED = "undeposited"
    DEPOSITED = "deposited"


class Payment(BaseModel):
    """
    Payment model for invoices and bills (QuickBooks Style)
    Supports multiple invoice/bill allocations per payment
    """
    __tablename__ = "payment"
    
    # Basic Info
    payment_number = Column(String(50), unique=True, nullable=False, index=True)
    payment_date = Column(Date, default=date.today, nullable=False)
    payment_method = Column(SQLEnum(PaymentMethod), nullable=False)
    payment_type = Column(SQLEnum(PaymentType), nullable=False)  # CUSTOMER_PAYMENT or VENDOR_PAYMENT
    
    # Amount
    amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Reference
    reference_number = Column(String(100), nullable=True)  # Check number, transaction ID, etc.
    
    # Customer Payment (for Invoices - Accounts Receivable)
    customer_id = Column(Integer, ForeignKey("customer.id"), nullable=True)
    
    # Vendor Payment (for Bills - Accounts Payable)
    vendor_id = Column(Integer, ForeignKey("vendor.id"), nullable=True)
    
    # Bank Account (for vendor payments - payment comes FROM this account)
    # For customer payments, goes TO Undeposited Funds first, then deposited to bank
    bank_account_id = Column(Integer, ForeignKey("bank_account.id"), nullable=True)
    
    # Deposit Status (for customer payments)
    deposit_status = Column(SQLEnum(DepositStatus), default=DepositStatus.UNDEPOSITED, nullable=False)
    deposit_id = Column(Integer, ForeignKey("deposit.id"), nullable=True)  # Linked deposit when deposited
    
    # Notes
    memo = Column(Text, nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company")
    customer = relationship("Customer")
    vendor = relationship("Vendor")
    bank_account = relationship("BankAccount", foreign_keys=[bank_account_id])
    deposit = relationship("Deposit", foreign_keys=[deposit_id], back_populates="payments")
    invoice_allocations = relationship("PaymentAllocation", foreign_keys="PaymentAllocation.payment_id", back_populates="payment", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Payment(number={self.payment_number}, amount={self.amount}, type={self.payment_type})>"


class PaymentAllocation(BaseModel):
    """
    Payment Allocation - tracks which invoices/bills a payment covers
    One payment can allocate to multiple invoices (for customer payments)
    or multiple bills (for vendor payments)
    """
    __tablename__ = "payment_allocation"
    
    # Payment
    payment_id = Column(Integer, ForeignKey("payment.id"), nullable=False, index=True)
    
    # Invoice Allocation (for customer payments)
    invoice_id = Column(Integer, ForeignKey("invoice.id"), nullable=True)
    
    # Bill Allocation (for vendor payments)
    bill_id = Column(Integer, ForeignKey("bill.id"), nullable=True)
    
    # Allocated Amount
    allocated_amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Discount Applied (if any)
    discount_amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    payment = relationship("Payment", foreign_keys=[payment_id], back_populates="invoice_allocations")
    invoice = relationship("Invoice")
    bill = relationship("Bill")
    company = relationship("Company")
    
    def __repr__(self):
        return f"<PaymentAllocation(payment={self.payment_id}, invoice={self.invoice_id}, bill={self.bill_id}, amount={self.allocated_amount})>"


class Deposit(BaseModel):
    """
    Deposit model - for depositing customer payments from Undeposited Funds to bank accounts
    """
    __tablename__ = "deposit"
    
    # Basic Info
    deposit_number = Column(String(50), unique=True, nullable=False, index=True)
    deposit_date = Column(Date, default=date.today, nullable=False)
    
    # Amount
    total_amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Bank Account (where money is deposited)
    bank_account_id = Column(Integer, ForeignKey("bank_account.id"), nullable=False)
    
    # Reconciliation
    is_reconciled = Column(Boolean, default=False, nullable=False)
    reconciled_date = Column(Date, nullable=True)
    
    # Notes
    memo = Column(Text, nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company")
    bank_account = relationship("BankAccount")
    payments = relationship("Payment", foreign_keys="Payment.deposit_id", back_populates="deposit")
    
    def __repr__(self):
        return f"<Deposit(number={self.deposit_number}, amount={self.total_amount}, bank={self.bank_account_id})>"

















