"""
Journal Entry Schemas - Double-Entry Bookkeeping
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal

class JournalLineBase(BaseModel):
    """Base schema for journal line - each line is either debit OR credit"""
    line_number: int
    description: Optional[str] = None
    debit_account_id: Optional[int] = None
    credit_account_id: Optional[int] = None
    amount: Decimal = Field(default=Decimal("0.00"), description="Amount for debit or credit")

class JournalLineCreate(JournalLineBase):
    """Schema for creating journal line"""
    pass

class JournalLineResponse(JournalLineBase):
    """Schema for journal line response"""
    id: int
    journal_entry_id: int
    debit_account_name: Optional[str] = None
    credit_account_name: Optional[str] = None
    debit_account_code: Optional[str] = None
    credit_account_code: Optional[str] = None

    class Config:
        from_attributes = True

class JournalEntryBase(BaseModel):
    """Base schema for journal entry"""
    entry_date: date = Field(default_factory=date.today)
    reference: Optional[str] = None
    description: Optional[str] = None

class JournalEntryCreate(JournalEntryBase):
    """Schema for creating journal entry"""
    lines: List[JournalLineCreate]

    @field_validator('lines')
    @classmethod
    def validate_balanced(cls, lines):
        """Ensure debits = credits"""
        total_debit = sum(line.amount for line in lines if line.debit_account_id is not None)
        total_credit = sum(line.amount for line in lines if line.credit_account_id is not None)
        if total_debit != total_credit:
            raise ValueError(f"Journal entry must be balanced. Debit: {total_debit}, Credit: {total_credit}")
        if total_debit == 0:
            raise ValueError("Journal entry must have at least one debit and one credit line")
        return lines

class JournalEntryUpdate(BaseModel):
    """Schema for updating journal entry"""
    entry_date: Optional[date] = None
    reference: Optional[str] = None
    description: Optional[str] = None
    is_posted: Optional[bool] = None
    lines: Optional[List[JournalLineCreate]] = None

class JournalEntryResponse(JournalEntryBase):
    """Schema for journal entry response"""
    id: int
    entry_number: str
    total_debit: Decimal
    total_credit: Decimal
    is_posted: bool
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    lines: List[JournalLineResponse] = []

    class Config:
        from_attributes = True





