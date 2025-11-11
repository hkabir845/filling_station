"""
Journal Entry Models (Double-Entry Bookkeeping)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Date, Text, Boolean
from sqlalchemy.orm import relationship
from decimal import Decimal
from datetime import date

from app.models.base import BaseModel


class JournalEntry(BaseModel):
    """
    Journal Entry header - for manual accounting entries
    """
    __tablename__ = "journal_entry"
    
    # Basic Info
    entry_number = Column(String(50), unique=True, nullable=False, index=True)
    entry_date = Column(Date, default=date.today, nullable=False)
    
    # Reference
    reference = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    
    # Total (must balance: total debits = total credits)
    total_debit = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    total_credit = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Status
    is_posted = Column(Boolean, default=False, nullable=False)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Relationships
    company = relationship("Company")
    creator = relationship("User", foreign_keys=[created_by], lazy='noload')  # Lazy load to avoid relationship errors
    lines = relationship("JournalEntryLine", back_populates="journal_entry", cascade="all, delete-orphan", lazy='noload')  # Explicit lazy to avoid auto-loading
    
    def __repr__(self):
        return f"<JournalEntry(number={self.entry_number}, date={self.entry_date})>"


class JournalEntryLine(BaseModel):
    """
    Journal Entry lines - individual debit/credit entries
    """
    __tablename__ = "journal_entry_line"
    
    # Line Info
    line_number = Column(Integer, nullable=False)
    description = Column(Text, nullable=True)
    
    # Accounts (Double-entry: one line debits, another credits)
    debit_account_id = Column(Integer, ForeignKey("chart_of_accounts.id"), nullable=True)
    credit_account_id = Column(Integer, ForeignKey("chart_of_accounts.id"), nullable=True)
    
    # Amount
    amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Foreign Keys
    journal_entry_id = Column(Integer, ForeignKey("journal_entry.id"), nullable=False)
    
    # Relationships
    journal_entry = relationship("JournalEntry", back_populates="lines")
    debit_account = relationship("ChartOfAccount", foreign_keys=[debit_account_id], back_populates="debit_lines")
    credit_account = relationship("ChartOfAccount", foreign_keys=[credit_account_id], back_populates="credit_lines")
    
    def __repr__(self):
        return f"<JournalEntryLine(entry={self.journal_entry_id}, line={self.line_number})>"








