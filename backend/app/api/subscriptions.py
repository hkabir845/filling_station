"""
Subscription & Billing Management API
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List, Optional
from decimal import Decimal
from datetime import date, datetime, timedelta

from app.database import get_db
from app.models.subscription import (
    SubscriptionPlan, Subscription, SubscriptionPayment, UsageTracking,
    PlanType, SubscriptionStatus, BillingCycle, PaymentStatus
)
from app.models.company import Company
from app.models.user import User, UserRole
from app.models.station import Station
from app.schemas.subscription import (
    SubscriptionPlanCreate, SubscriptionPlanUpdate, SubscriptionPlanResponse,
    SubscriptionCreate, SubscriptionUpdate, SubscriptionResponse, SubscriptionWithUsageResponse,
    SubscriptionPaymentCreate, SubscriptionPaymentResponse,
    UsageTrackingCreate, UsageTrackingResponse,
    PlanWithSubscriptionCountResponse
)
from app.utils.security import check_permission, get_current_active_user
from app.utils.auto_numbering import generate_next_number

router = APIRouter()


# ============================================================================
# Subscription Plans API
# ============================================================================

@router.get("/plans", response_model=List[SubscriptionPlanResponse])
def get_plans(
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    """Get all subscription plans"""
    query = db.query(SubscriptionPlan)
    if active_only:
        query = query.filter(SubscriptionPlan.is_active == True)
    plans = query.order_by(SubscriptionPlan.display_order, SubscriptionPlan.price_monthly).all()
    return plans


@router.get("/plans/{plan_id}", response_model=SubscriptionPlanResponse)
def get_plan(plan_id: int, db: Session = Depends(get_db)):
    """Get a specific subscription plan"""
    plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    return plan


@router.post("/plans", response_model=SubscriptionPlanResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def create_plan(
    plan_data: SubscriptionPlanCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new subscription plan (Admin only)"""
    # Check if plan code already exists
    existing = db.query(SubscriptionPlan).filter(SubscriptionPlan.plan_code == plan_data.plan_code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Plan code already exists")
    
    plan = SubscriptionPlan(**plan_data.dict())
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


@router.put("/plans/{plan_id}", response_model=SubscriptionPlanResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def update_plan(
    plan_id: int,
    plan_data: SubscriptionPlanUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a subscription plan (Admin only)"""
    plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    update_data = plan_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(plan, field, value)
    
    db.commit()
    db.refresh(plan)
    return plan


# ============================================================================
# Company Subscriptions API
# ============================================================================

@router.get("/my-subscription", response_model=SubscriptionWithUsageResponse)
def get_my_subscription(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get current company's subscription"""
    company_id = current_user.company_id or 1
    subscription = db.query(Subscription).filter(Subscription.company_id == company_id).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No subscription found for this company")
    
    # Get usage data
    current_usage = get_current_usage(company_id, db)
    
    # Get recent payments
    recent_payments = db.query(SubscriptionPayment).filter(
        SubscriptionPayment.subscription_id == subscription.id
    ).order_by(SubscriptionPayment.created_at.desc()).limit(5).all()
    
    # Get usage records
    usage_records = db.query(UsageTracking).filter(
        UsageTracking.subscription_id == subscription.id
    ).order_by(UsageTracking.tracked_at.desc()).limit(10).all()
    
    result = {
        "id": subscription.id,
        "company_id": subscription.company_id,
        "plan_id": subscription.plan_id,
        "plan": subscription.plan,
        "status": subscription.status,
        "billing_cycle": subscription.billing_cycle,
        "price": float(subscription.price),
        "trial_start_date": subscription.trial_start_date,
        "trial_end_date": subscription.trial_end_date,
        "current_period_start": subscription.current_period_start,
        "current_period_end": subscription.current_period_end,
        "cancel_at_period_end": subscription.cancel_at_period_end,
        "cancelled_at": subscription.cancelled_at,
        "payment_method_type": subscription.payment_method_type,
        "limits": subscription.plan.limits if subscription.plan else None,
        "current_usage": current_usage,
        "created_at": subscription.created_at,
        "updated_at": subscription.updated_at,
        "usage_records": usage_records,
        "recent_payments": recent_payments
    }
    
    return result


@router.post("/subscribe", response_model=SubscriptionResponse, status_code=status.HTTP_201_CREATED)
def create_subscription(
    subscription_data: SubscriptionCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create or update company subscription"""
    company_id = current_user.company_id or 1
    
    # Get plan
    plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.id == subscription_data.plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    if not plan.is_active:
        raise HTTPException(status_code=400, detail="Plan is not active")
    
    # Check if subscription already exists
    existing_subscription = db.query(Subscription).filter(Subscription.company_id == company_id).first()
    
    if existing_subscription:
        # Update existing subscription
        existing_subscription.plan_id = subscription_data.plan_id
        existing_subscription.billing_cycle = subscription_data.billing_cycle
        if subscription_data.payment_method_id:
            existing_subscription.payment_method_id = subscription_data.payment_method_id
        if subscription_data.payment_method_type:
            existing_subscription.payment_method_type = subscription_data.payment_method_type
        
        # Calculate price based on billing cycle
        if subscription_data.billing_cycle == BillingCycle.MONTHLY:
            existing_subscription.price = plan.price_monthly
        elif subscription_data.billing_cycle == BillingCycle.QUARTERLY:
            existing_subscription.price = plan.price_quarterly
        elif subscription_data.billing_cycle == BillingCycle.YEARLY:
            existing_subscription.price = plan.price_yearly
        else:
            existing_subscription.price = plan.price_monthly
        
        # Update period dates
        if existing_subscription.status == SubscriptionStatus.TRIAL:
            existing_subscription.trial_end_date = date.today() + timedelta(days=plan.trial_days)
        
        existing_subscription.status = SubscriptionStatus.ACTIVE
        db.commit()
        db.refresh(existing_subscription)
        return existing_subscription
    
    # Create new subscription
    # Calculate price based on billing cycle
    if subscription_data.billing_cycle == BillingCycle.MONTHLY:
        price = plan.price_monthly
    elif subscription_data.billing_cycle == BillingCycle.QUARTERLY:
        price = plan.price_quarterly
    elif subscription_data.billing_cycle == BillingCycle.YEARLY:
        price = plan.price_yearly
    else:
        price = plan.price_monthly
    
    # Calculate period dates
    today = date.today()
    if subscription_data.billing_cycle == BillingCycle.MONTHLY:
        period_end = today + timedelta(days=30)
    elif subscription_data.billing_cycle == BillingCycle.QUARTERLY:
        period_end = today + timedelta(days=90)
    elif subscription_data.billing_cycle == BillingCycle.YEARLY:
        period_end = today + timedelta(days=365)
    else:
        period_end = today + timedelta(days=30)
    
    # Trial period
    trial_start = today if plan.trial_days > 0 else None
    trial_end = today + timedelta(days=plan.trial_days) if plan.trial_days > 0 else None
    sub_status = SubscriptionStatus.TRIAL if plan.trial_days > 0 else SubscriptionStatus.ACTIVE
    
    subscription = Subscription(
        company_id=company_id,
        plan_id=subscription_data.plan_id,
        status=sub_status,
        billing_cycle=subscription_data.billing_cycle,
        price=price,
        trial_start_date=trial_start,
        trial_end_date=trial_end,
        current_period_start=today,
        current_period_end=period_end,
        payment_method_id=subscription_data.payment_method_id,
        payment_method_type=subscription_data.payment_method_type
    )
    
    db.add(subscription)
    db.commit()
    db.refresh(subscription)
    
    return subscription


@router.put("/my-subscription", response_model=SubscriptionResponse)
def update_my_subscription(
    subscription_data: SubscriptionUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update current company's subscription"""
    company_id = current_user.company_id or 1
    subscription = db.query(Subscription).filter(Subscription.company_id == company_id).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No subscription found")
    
    update_data = subscription_data.dict(exclude_unset=True)
    
    # Handle plan change
    if 'plan_id' in update_data:
        plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.id == update_data['plan_id']).first()
        if not plan:
            raise HTTPException(status_code=404, detail="Plan not found")
        subscription.plan_id = update_data['plan_id']
        
        # Recalculate price
        billing_cycle = update_data.get('billing_cycle', subscription.billing_cycle)
        if billing_cycle == BillingCycle.MONTHLY:
            subscription.price = plan.price_monthly
        elif billing_cycle == BillingCycle.QUARTERLY:
            subscription.price = plan.price_quarterly
        elif billing_cycle == BillingCycle.YEARLY:
            subscription.price = plan.price_yearly
    
    if 'billing_cycle' in update_data:
        subscription.billing_cycle = update_data['billing_cycle']
    
    if 'cancel_at_period_end' in update_data:
        subscription.cancel_at_period_end = update_data['cancel_at_period_end']
        if update_data['cancel_at_period_end']:
            subscription.cancelled_at = date.today()
    
    if 'payment_method_id' in update_data:
        subscription.payment_method_id = update_data['payment_method_id']
    
    if 'payment_method_type' in update_data:
        subscription.payment_method_type = update_data['payment_method_type']
    
    db.commit()
    db.refresh(subscription)
    return subscription


@router.post("/my-subscription/cancel", response_model=SubscriptionResponse)
def cancel_subscription(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Cancel subscription at period end"""
    company_id = current_user.company_id or 1
    subscription = db.query(Subscription).filter(Subscription.company_id == company_id).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No subscription found")
    
    subscription.cancel_at_period_end = True
    subscription.cancelled_at = date.today()
    db.commit()
    db.refresh(subscription)
    return subscription


@router.post("/my-subscription/reactivate", response_model=SubscriptionResponse)
def reactivate_subscription(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Reactivate cancelled subscription"""
    company_id = current_user.company_id or 1
    subscription = db.query(Subscription).filter(Subscription.company_id == company_id).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No subscription found")
    
    subscription.cancel_at_period_end = False
    subscription.cancelled_at = None
    subscription.status = SubscriptionStatus.ACTIVE
    db.commit()
    db.refresh(subscription)
    return subscription


# ============================================================================
# Usage Tracking API
# ============================================================================

def get_current_usage(company_id: int, db: Session) -> dict:
    """Get current usage metrics for a company"""
    usage = {
        "stations": db.query(Station).filter(
            Station.company_id == company_id,
            Station.is_deleted == False
        ).count(),
        "users": db.query(User).filter(
            User.company_id == company_id,
            User.is_deleted == False
        ).count(),
    }
    return usage


@router.get("/usage", response_model=dict)
def get_usage(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get current usage metrics"""
    company_id = current_user.company_id or 1
    subscription = db.query(Subscription).filter(Subscription.company_id == company_id).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No subscription found")
    
    current_usage = get_current_usage(company_id, db)
    limits = subscription.plan.limits if subscription.plan else {}
    
    return {
        "usage": current_usage,
        "limits": limits,
        "subscription_status": subscription.status.value
    }


@router.post("/usage/track", response_model=UsageTrackingResponse)
def track_usage(
    usage_data: UsageTrackingCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Track usage metrics (usually called by system)"""
    company_id = current_user.company_id or 1
    subscription = db.query(Subscription).filter(Subscription.company_id == company_id).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No subscription found")
    
    usage = UsageTracking(
        subscription_id=subscription.id,
        company_id=company_id,
        **usage_data.dict()
    )
    
    db.add(usage)
    db.commit()
    db.refresh(usage)
    return usage


# ============================================================================
# Payment History API
# ============================================================================

@router.get("/payments", response_model=List[SubscriptionPaymentResponse])
def get_payment_history(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get subscription payment history"""
    company_id = current_user.company_id or 1
    subscription = db.query(Subscription).filter(Subscription.company_id == company_id).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No subscription found")
    
    payments = db.query(SubscriptionPayment).filter(
        SubscriptionPayment.subscription_id == subscription.id
    ).order_by(SubscriptionPayment.created_at.desc()).all()
    
    return payments



