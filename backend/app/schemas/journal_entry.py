"""
Journal Entry Schemas - Double-Entry Bookkeeping
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal

class JournalLineBase(BaseModel):
    """Base schema for journal line"""
    account_id: int
    debit: Decimal = Field(default=Decimal("0.00"))
    credit: Decimal = Field(default=Decimal("0.00"))
    description: Optional[str] = None

class JournalLineCreate(JournalLineBase):
    """Schema for creating journal line"""
    pass

class JournalLineResponse(JournalLineBase):
    """Schema for journal line response"""
    id: int
    journal_entry_id: int

    class Config:
        from_attributes = True

class JournalEntryBase(BaseModel):
    """Base schema for journal entry"""
    entry_date: date = Field(default_factory=date.today)
    reference: Optional[str] = None
    description: str
    entry_type: str = Field(default="MANUAL", description="MANUAL, AUTO, ADJUSTMENT")
    source_type: Optional[str] = Field(None, description="SALE, PURCHASE, DIP_ADJUSTMENT, etc.")
    source_id: Optional[int] = None

class JournalEntryCreate(JournalEntryBase):
    """Schema for creating journal entry"""
    lines: List[JournalLineCreate]

    @field_validator('lines')
    @classmethod
    def validate_balanced(cls, lines):
        """Ensure debits = credits"""
        total_debit = sum(line.debit for line in lines)
        total_credit = sum(line.credit for line in lines)
        if total_debit != total_credit:
            raise ValueError(f"Journal entry must be balanced. Debit: {total_debit}, Credit: {total_credit}")
        return lines

class JournalEntryUpdate(BaseModel):
    """Schema for updating journal entry"""
    entry_date: Optional[date] = None
    reference: Optional[str] = None
    description: Optional[str] = None
    is_posted: Optional[bool] = None

class JournalEntryResponse(JournalEntryBase):
    """Schema for journal entry response"""
    id: int
    is_posted: bool
    created_by: int
    created_at: datetime
    updated_at: datetime
    lines: List[JournalLineResponse]

    class Config:
        from_attributes = True



