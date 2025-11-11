"""
Subscription Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import date, datetime
from decimal import Decimal
from app.models.subscription import PlanType, SubscriptionStatus, BillingCycle, PaymentStatus


# ============================================================================
# Subscription Plan Schemas
# ============================================================================

class SubscriptionPlanBase(BaseModel):
    """Base schema for subscription plan"""
    plan_code: str
    plan_name: str
    plan_type: PlanType
    description: Optional[str] = None
    price_monthly: Decimal = Field(default=Decimal("0.00"))
    price_quarterly: Decimal = Field(default=Decimal("0.00"))
    price_yearly: Decimal = Field(default=Decimal("0.00"))
    currency: str = Field(default="USD", max_length=3)
    features: Optional[List[str]] = None
    limits: Optional[Dict[str, Any]] = None
    trial_days: int = Field(default=0, ge=0)
    is_featured: bool = False
    display_order: int = 0


class SubscriptionPlanCreate(SubscriptionPlanBase):
    """Schema for creating subscription plan"""
    pass


class SubscriptionPlanUpdate(BaseModel):
    """Schema for updating subscription plan"""
    plan_name: Optional[str] = None
    description: Optional[str] = None
    price_monthly: Optional[Decimal] = None
    price_quarterly: Optional[Decimal] = None
    price_yearly: Optional[Decimal] = None
    currency: Optional[str] = None
    features: Optional[List[str]] = None
    limits: Optional[Dict[str, Any]] = None
    trial_days: Optional[int] = None
    is_featured: Optional[bool] = None
    display_order: Optional[int] = None
    is_active: Optional[bool] = None


class SubscriptionPlanResponse(SubscriptionPlanBase):
    """Schema for subscription plan response"""
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# Subscription Schemas
# ============================================================================

class SubscriptionBase(BaseModel):
    """Base schema for subscription"""
    plan_id: int
    billing_cycle: BillingCycle = BillingCycle.MONTHLY


class SubscriptionCreate(SubscriptionBase):
    """Schema for creating subscription"""
    payment_method_id: Optional[str] = None
    payment_method_type: Optional[str] = None


class SubscriptionUpdate(BaseModel):
    """Schema for updating subscription"""
    plan_id: Optional[int] = None
    billing_cycle: Optional[BillingCycle] = None
    cancel_at_period_end: Optional[bool] = None
    payment_method_id: Optional[str] = None
    payment_method_type: Optional[str] = None


class SubscriptionResponse(BaseModel):
    """Schema for subscription response"""
    id: int
    company_id: int
    plan_id: int
    plan: SubscriptionPlanResponse
    status: SubscriptionStatus
    billing_cycle: BillingCycle
    price: Decimal
    trial_start_date: Optional[date] = None
    trial_end_date: Optional[date] = None
    current_period_start: date
    current_period_end: date
    cancel_at_period_end: bool
    cancelled_at: Optional[date] = None
    payment_method_type: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    # Usage limits
    limits: Optional[Dict[str, Any]] = None
    current_usage: Optional[Dict[str, int]] = None

    class Config:
        from_attributes = True


# ============================================================================
# Subscription Payment Schemas
# ============================================================================

class SubscriptionPaymentBase(BaseModel):
    """Base schema for subscription payment"""
    amount: Decimal
    currency: str = Field(default="USD", max_length=3)
    due_date: date
    period_start: date
    period_end: date
    notes: Optional[str] = None


class SubscriptionPaymentCreate(SubscriptionPaymentBase):
    """Schema for creating subscription payment"""
    subscription_id: int
    external_payment_id: Optional[str] = None
    external_invoice_id: Optional[str] = None


class SubscriptionPaymentResponse(SubscriptionPaymentBase):
    """Schema for subscription payment response"""
    id: int
    subscription_id: int
    company_id: int
    payment_number: str
    status: PaymentStatus
    paid_date: Optional[date] = None
    external_payment_id: Optional[str] = None
    external_invoice_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# Usage Tracking Schemas
# ============================================================================

class UsageTrackingBase(BaseModel):
    """Base schema for usage tracking"""
    metric_name: str
    metric_value: int = Field(ge=0)
    period_start: date
    period_end: date
    tracked_at: date = Field(default_factory=date.today)


class UsageTrackingCreate(UsageTrackingBase):
    """Schema for creating usage tracking"""
    subscription_id: int


class UsageTrackingResponse(UsageTrackingBase):
    """Schema for usage tracking response"""
    id: int
    subscription_id: int
    company_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# Combined Response Schemas
# ============================================================================

class SubscriptionWithUsageResponse(SubscriptionResponse):
    """Subscription response with usage data"""
    usage_records: List[UsageTrackingResponse] = []
    recent_payments: List[SubscriptionPaymentResponse] = []


class PlanWithSubscriptionCountResponse(SubscriptionPlanResponse):
    """Plan response with subscription count"""
    active_subscriptions_count: int = 0



