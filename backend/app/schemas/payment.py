"""
Payment Schemas (QuickBooks Style)
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal


# Payment Allocation Schemas
class PaymentAllocationCreate(BaseModel):
    """Schema for creating payment allocation"""
    invoice_id: Optional[int] = None
    bill_id: Optional[int] = None
    allocated_amount: Decimal
    discount_amount: Decimal = Decimal("0.00")


class PaymentAllocationResponse(BaseModel):
    """Schema for payment allocation response"""
    id: int
    payment_id: int
    invoice_id: Optional[int] = None
    bill_id: Optional[int] = None
    allocated_amount: Decimal
    discount_amount: Decimal
    
    class Config:
        from_attributes = True


# Payment Received (Customer Payment - AR) Schemas
class CustomerPaymentCreate(BaseModel):
    """Schema for creating customer payment (Payment Received)"""
    customer_id: int
    payment_date: date = Field(default_factory=date.today)
    payment_method: str = Field(default="cash")  # cash, check, credit_card, etc.
    amount: Decimal
    reference_number: Optional[str] = None  # Check number, transaction ID
    memo: Optional[str] = None
    allocations: List[PaymentAllocationCreate]  # List of invoices to pay
    # Note: Payment goes to Undeposited Funds automatically


class CustomerPaymentResponse(BaseModel):
    """Schema for customer payment response"""
    id: int
    payment_number: str
    payment_date: date
    payment_method: str
    payment_type: str
    amount: Decimal
    reference_number: Optional[str] = None
    customer_id: int
    deposit_status: str
    deposit_id: Optional[int] = None
    memo: Optional[str] = None
    allocations: List[PaymentAllocationResponse] = []
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Payment Made (Vendor Payment - AP) Schemas
class VendorPaymentCreate(BaseModel):
    """Schema for creating vendor payment (Payment Made)"""
    vendor_id: int
    payment_date: date = Field(default_factory=date.today)
    payment_method: str = Field(default="check")
    amount: Decimal
    bank_account_id: int  # Account to pay FROM
    reference_number: Optional[str] = None  # Check number, transaction ID
    memo: Optional[str] = None
    allocations: List[PaymentAllocationCreate]  # List of bills to pay


class VendorPaymentResponse(BaseModel):
    """Schema for vendor payment response"""
    id: int
    payment_number: str
    payment_date: date
    payment_method: str
    payment_type: str
    amount: Decimal
    reference_number: Optional[str] = None
    vendor_id: int
    bank_account_id: int
    memo: Optional[str] = None
    allocations: List[PaymentAllocationResponse] = []
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Deposit Schemas
class DepositCreate(BaseModel):
    """Schema for creating deposit"""
    deposit_date: date = Field(default_factory=date.today)
    bank_account_id: int
    payment_ids: List[int]  # Payments to include in deposit
    memo: Optional[str] = None


class DepositResponse(BaseModel):
    """Schema for deposit response"""
    id: int
    deposit_number: str
    deposit_date: date
    total_amount: Decimal
    bank_account_id: int
    is_reconciled: bool
    reconciled_date: Optional[date] = None
    memo: Optional[str] = None
    payment_count: int = 0
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Outstanding Invoices/Bills Schemas
class OutstandingInvoice(BaseModel):
    """Schema for outstanding invoice"""
    id: int
    invoice_number: str
    invoice_date: date
    due_date: Optional[date] = None
    customer_id: int
    customer_name: str
    total_amount: Decimal
    amount_paid: Decimal
    balance_due: Decimal
    days_overdue: Optional[int] = None
    
    class Config:
        from_attributes = True


class OutstandingBill(BaseModel):
    """Schema for outstanding bill"""
    id: int
    bill_number: str
    bill_date: date
    due_date: Optional[date] = None
    vendor_id: int
    vendor_name: str
    total_amount: Decimal
    amount_paid: Decimal
    balance_due: Decimal
    days_overdue: Optional[int] = None
    
    class Config:
        from_attributes = True


# Undeposited Funds Schema
class UndepositedFundsSummary(BaseModel):
    """Schema for undeposited funds summary"""
    total_amount: Decimal
    payment_count: int
    payments: List[CustomerPaymentResponse] = []
