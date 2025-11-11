"""
Subscription and Billing Models for SaaS
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Date, Text, Boolean, Enum as SQLEnum, JSON
from sqlalchemy.orm import relationship
from decimal import Decimal
from datetime import date, datetime
from enum import Enum

from app.models.base import BaseModel


class PlanType(str, Enum):
    """Subscription plan types"""
    FREE = "free"
    BASIC = "basic"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"
    CUSTOM = "custom"


class SubscriptionStatus(str, Enum):
    """Subscription status"""
    TRIAL = "trial"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    PAST_DUE = "past_due"


class BillingCycle(str, Enum):
    """Billing cycle options"""
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"
    LIFETIME = "lifetime"


class PaymentStatus(str, Enum):
    """Payment status"""
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"
    CANCELLED = "cancelled"


class SubscriptionPlan(BaseModel):
    """
    Subscription Plan model - defines available plans
    """
    __tablename__ = "subscription_plan"
    
    # Plan Info
    plan_code = Column(String(50), unique=True, nullable=False, index=True)  # FREE, BASIC, PRO, ENTERPRISE
    plan_name = Column(String(100), nullable=False)  # Free Plan, Basic Plan, etc.
    plan_type = Column(SQLEnum(PlanType), nullable=False)
    description = Column(Text, nullable=True)
    
    # Pricing
    price_monthly = Column(Numeric(10, 2), default=Decimal("0.00"), nullable=False)
    price_quarterly = Column(Numeric(10, 2), default=Decimal("0.00"), nullable=False)
    price_yearly = Column(Numeric(10, 2), default=Decimal("0.00"), nullable=False)
    currency = Column(String(3), default="USD", nullable=False)
    
    # Features & Limits (stored as JSON for flexibility)
    features = Column(JSON, nullable=True)  # List of feature names
    limits = Column(JSON, nullable=True)  # { "stations": 1, "users": 3, "storage_gb": 10 }
    
    # Trial
    trial_days = Column(Integer, default=0, nullable=False)  # Free trial period in days
    
    # Display
    is_featured = Column(Boolean, default=False, nullable=False)
    display_order = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    subscriptions = relationship("Subscription", back_populates="plan")
    
    def __repr__(self):
        return f"<SubscriptionPlan(code={self.plan_code}, name={self.plan_name})>"


class Subscription(BaseModel):
    """
    Subscription model - tracks company subscriptions
    """
    __tablename__ = "subscription"
    
    # Company
    company_id = Column(Integer, ForeignKey("company.id"), unique=True, nullable=False, index=True)
    
    # Plan
    plan_id = Column(Integer, ForeignKey("subscription_plan.id"), nullable=False)
    
    # Status
    status = Column(SQLEnum(SubscriptionStatus), default=SubscriptionStatus.TRIAL, nullable=False)
    
    # Billing
    billing_cycle = Column(SQLEnum(BillingCycle), default=BillingCycle.MONTHLY, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)  # Current subscription price
    
    # Dates
    trial_start_date = Column(Date, nullable=True)
    trial_end_date = Column(Date, nullable=True)
    current_period_start = Column(Date, nullable=False)
    current_period_end = Column(Date, nullable=False)
    cancel_at_period_end = Column(Boolean, default=False, nullable=False)
    cancelled_at = Column(Date, nullable=True)
    
    # Payment Method
    payment_method_id = Column(String(200), nullable=True)  # External payment method ID (Stripe, etc.)
    payment_method_type = Column(String(50), nullable=True)  # card, bank_account, etc.
    
    # Additional Data (renamed from metadata - metadata is reserved in SQLAlchemy)
    extra_data = Column(JSON, nullable=True)  # Additional subscription data
    
    # Relationships
    company = relationship("Company", back_populates="subscription")
    plan = relationship("SubscriptionPlan", back_populates="subscriptions")
    payments = relationship("SubscriptionPayment", back_populates="subscription", order_by="SubscriptionPayment.created_at.desc()")
    usage_records = relationship("UsageTracking", back_populates="subscription")
    
    def __repr__(self):
        return f"<Subscription(company={self.company_id}, plan={self.plan_id}, status={self.status})>"


class SubscriptionPayment(BaseModel):
    """
    Subscription Payment model - tracks subscription payments
    """
    __tablename__ = "subscription_payment"
    
    # Subscription
    subscription_id = Column(Integer, ForeignKey("subscription.id"), nullable=False, index=True)
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Payment Info
    payment_number = Column(String(50), unique=True, nullable=False, index=True)
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="USD", nullable=False)
    
    # Status
    status = Column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False)
    
    # Dates
    due_date = Column(Date, nullable=False)
    paid_date = Column(Date, nullable=True)
    
    # External Payment
    external_payment_id = Column(String(200), nullable=True)  # Stripe payment intent ID, etc.
    external_invoice_id = Column(String(200), nullable=True)  # Stripe invoice ID, etc.
    
    # Billing Period
    period_start = Column(Date, nullable=False)
    period_end = Column(Date, nullable=False)
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Relationships
    subscription = relationship("Subscription", back_populates="payments")
    company = relationship("Company")
    
    def __repr__(self):
        return f"<SubscriptionPayment(number={self.payment_number}, amount={self.amount}, status={self.status})>"


class UsageTracking(BaseModel):
    """
    Usage Tracking model - tracks resource usage for billing
    """
    __tablename__ = "usage_tracking"
    
    # Subscription
    subscription_id = Column(Integer, ForeignKey("subscription.id"), nullable=False, index=True)
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False, index=True)
    
    # Usage Metrics
    metric_name = Column(String(50), nullable=False, index=True)  # stations, users, storage_gb, etc.
    metric_value = Column(Integer, default=0, nullable=False)  # Current usage value
    
    # Period
    period_start = Column(Date, nullable=False)
    period_end = Column(Date, nullable=False)
    
    # Tracking Date
    tracked_at = Column(Date, default=date.today, nullable=False)
    
    # Relationships
    subscription = relationship("Subscription", back_populates="usage_records")
    
    def __repr__(self):
        return f"<UsageTracking(company={self.company_id}, metric={self.metric_name}, value={self.metric_value})>"

