"""
Fund Transfer Models (QuickBooks Style)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Date, Text, Boolean
from sqlalchemy.orm import relationship
from decimal import Decimal
from datetime import date

from app.models.base import BaseModel


class FundTransfer(BaseModel):
    """
    Fund Transfer model - for transferring funds between bank accounts
    Similar to QuickBooks Transfer feature
    """
    __tablename__ = "fund_transfer"
    
    # Basic Info
    transfer_number = Column(String(50), unique=True, nullable=False, index=True)
    transfer_date = Column(Date, default=date.today, nullable=False)
    
    # Accounts
    from_account_id = Column(Integer, ForeignKey("bank_account.id"), nullable=False)
    to_account_id = Column(Integer, ForeignKey("bank_account.id"), nullable=False)
    
    # Amount
    amount = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Description
    memo = Column(Text, nullable=True)
    
    # Status
    is_posted = Column(Boolean, default=False, nullable=False)
    
    # Related Journal Entry (auto-created)
    journal_entry_id = Column(Integer, ForeignKey("journal_entry.id"), nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Relationships
    company = relationship("Company")
    creator = relationship("User", foreign_keys=[created_by], lazy='noload')
    from_account = relationship("BankAccount", foreign_keys=[from_account_id])
    to_account = relationship("BankAccount", foreign_keys=[to_account_id])
    journal_entry = relationship("JournalEntry", lazy='noload')
    
    def __repr__(self):
        return f"<FundTransfer(number={self.transfer_number}, from={self.from_account_id}, to={self.to_account_id}, amount={self.amount})>"

