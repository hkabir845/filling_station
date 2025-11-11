"""
POS (Point of Sale) Schemas for unified fuel/general checkout
"""
from __future__ import annotations

from decimal import Decimal
from typing import List, Optional, Literal

from pydantic import BaseModel, Field

from app.models.invoice import InvoiceSource
from app.models.payment import PaymentMethod


class POSLineItem(BaseModel):
    """General product/service line item used by the POS"""
    item_id: int
    quantity: Decimal = Field(gt=Decimal("0"))
    unit_price: Optional[Decimal] = None
    discount_percent: Optional[Decimal] = Decimal("0")
    description: Optional[str] = None


class POSFuelDetails(BaseModel):
    """Fuel-specific capture details"""
    nozzle_id: int
    quantity: Decimal = Field(gt=Decimal("0"))
    unit_price: Optional[Decimal] = None
    capture_meter_reading: bool = True


class POSSaleCreate(BaseModel):
    """Unified POS sale payload"""
    sale_type: Literal["fuel", "general", "mixed"] = "fuel"
    customer_id: Optional[int] = None
    payment_method: PaymentMethod = PaymentMethod.CASH
    reference_number: Optional[str] = None
    fuel: Optional[POSFuelDetails] = None
    items: List[POSLineItem] = Field(default_factory=list)
    memo: Optional[str] = None
    shift_session_id: Optional[int] = None
    invoice_source: Optional[InvoiceSource] = None


class POSSaleSummary(BaseModel):
    """High level invoice summary returned to the POS"""
    invoice_id: int
    invoice_number: str
    source: InvoiceSource
    total_amount: Decimal
    balance_due: Decimal


class POSSaleResponse(BaseModel):
    """POS sale response includes invoice and optional fuel receipt"""
    invoice: POSSaleSummary
    nozzle_sale_id: Optional[int] = None
    nozzle_sale_number: Optional[str] = None


