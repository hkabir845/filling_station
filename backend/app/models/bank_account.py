"""
Bank Account Models (QuickBooks Style)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Date, Enum as SQLEnum, Text, Boolean
from sqlalchemy.orm import relationship
from enum import Enum
from decimal import Decimal
from datetime import date

from app.models.base import BaseModel


class BankAccount(BaseModel):
    """
    Bank account model with QuickBooks-style opening balances
    """
    __tablename__ = "bank_account"
    
    # Basic Info
    account_number = Column(String(50), unique=True, nullable=False, index=True)
    account_name = Column(String(200), nullable=False, index=True)
    bank_name = Column(String(200), nullable=False)
    
    # Account Details
    routing_number = Column(String(50), nullable=True)
    account_type = Column(String(50), nullable=True)  # Checking, Savings, Money Market, etc.
    
    # Financial Info with QuickBooks-style opening balance
    opening_balance = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    opening_balance_date = Column(Date, default=date.today, nullable=True)
    current_balance = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Integration with Chart of Accounts
    chart_account_id = Column(Integer, ForeignKey("chart_of_accounts.id"), nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company", back_populates="bank_accounts")
    chart_account = relationship("ChartOfAccount")
    transactions = relationship("BankTransaction", back_populates="bank_account", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<BankAccount(number={self.account_number}, name={self.account_name}, balance={self.current_balance})>"


class BankTransaction(BaseModel):
    """
    Bank transaction model for deposits, withdrawals, transfers
    """
    __tablename__ = "bank_transaction"
    
    # Transaction Info
    transaction_number = Column(String(50), unique=True, nullable=False, index=True)
    transaction_date = Column(Date, default=date.today, nullable=False)
    transaction_type = Column(String(50), nullable=False)  # Deposit, Withdrawal, Transfer, Fee, etc.
    
    # Amounts
    amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Description
    payee = Column(String(200), nullable=True)
    memo = Column(Text, nullable=True)
    reference_number = Column(String(50), nullable=True)  # Check number, reference, etc.
    
    # Reconciliation
    is_reconciled = Column(Boolean, default=False, nullable=False)
    reconciled_date = Column(Date, nullable=True)
    
    # Foreign Keys
    bank_account_id = Column(Integer, ForeignKey("bank_account.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    bank_account = relationship("BankAccount", back_populates="transactions")
    company = relationship("Company")
    
    def __repr__(self):
        return f"<BankTransaction(number={self.transaction_number}, type={self.transaction_type}, amount={self.amount})>"
