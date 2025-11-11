"""
Invoice Schemas
"""
from pydantic import BaseModel
from typing import List, Optional
from decimal import Decimal
from datetime import date

from app.models.invoice import InvoiceStatus, InvoiceSource


class InvoiceLineItemBase(BaseModel):
    """Base invoice line item schema"""
    item_id: Optional[int] = None
    description: Optional[str] = None
    quantity: Decimal
    unit_price: Decimal


class InvoiceLineItemCreate(InvoiceLineItemBase):
    """Create invoice line item schema"""
    pass


class InvoiceLineItemResponse(InvoiceLineItemBase):
    """Invoice line item response schema"""
    id: int
    line_number: int
    amount: Decimal
    
    class Config:
        from_attributes = True


class InvoiceBase(BaseModel):
    """Base invoice schema"""
    customer_id: int
    invoice_date: date
    due_date: Optional[date] = None
    source: InvoiceSource = InvoiceSource.MANUAL
    pos_receipt_number: Optional[str] = None
    pos_session_id: Optional[int] = None


class InvoiceCreate(InvoiceBase):
    """Create invoice schema"""
    company_id: int
    line_items: List[InvoiceLineItemCreate]


class InvoiceResponse(InvoiceBase):
    """Invoice response schema"""
    id: int
    invoice_number: str
    status: InvoiceStatus
    source: InvoiceSource
    pos_receipt_number: Optional[str]
    pos_session_id: Optional[int]
    subtotal: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    balance_due: Decimal
    line_items: List[InvoiceLineItemResponse]
    
    class Config:
        from_attributes = True

















