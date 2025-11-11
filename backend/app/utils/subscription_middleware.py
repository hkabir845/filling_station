"""
Subscription Middleware - Enforces plan limits and subscription status
"""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.models.subscription import Subscription, SubscriptionStatus
from app.models.station import Station
from app.models.user import User
from app.models.company import Company


def check_subscription_status(subscription: Optional[Subscription]) -> bool:
    """Check if subscription is active"""
    if not subscription:
        return False
    
    # Check if subscription is active or in trial
    if subscription.status in [SubscriptionStatus.ACTIVE, SubscriptionStatus.TRIAL]:
        # Check if trial has expired
        if subscription.status == SubscriptionStatus.TRIAL:
            if subscription.trial_end_date and subscription.trial_end_date < date.today():
                return False
        # Check if period has ended
        if subscription.current_period_end < date.today():
            return False
        return True
    
    return False


def check_plan_limit(
    subscription: Optional[Subscription],
    metric_name: str,
    current_count: int,
    db: Session
) -> tuple[bool, Optional[str]]:
    """
    Check if usage is within plan limits
    Returns: (is_allowed, error_message)
    """
    if not subscription:
        return False, "No active subscription found"
    
    # Check subscription status
    if not check_subscription_status(subscription):
        return False, "Subscription is not active. Please renew your subscription."
    
    # Get plan limits
    limits = subscription.plan.limits if subscription.plan and subscription.plan.limits else {}
    
    # Check if metric has a limit
    if metric_name not in limits:
        # No limit set for this metric, allow
        return True, None
    
    limit = limits.get(metric_name)
    
    # If limit is None or -1, it means unlimited
    if limit is None or limit == -1:
        return True, None
    
    # Check if current usage exceeds limit
    if current_count >= limit:
        return False, f"Plan limit reached for {metric_name}. You have {limit} {metric_name} allowed. Please upgrade your plan."
    
    return True, None


def enforce_station_limit(
    company_id: int,
    db: Session,
    check_existing: bool = True
) -> tuple[bool, Optional[str]]:
    """
    Enforce station limit for a company
    Returns: (is_allowed, error_message)
    """
    subscription = db.query(Subscription).filter(Subscription.company_id == company_id).first()
    
    if not subscription:
        return False, "No active subscription found"
    
    # Get current station count
    current_count = db.query(Station).filter(
        Station.company_id == company_id,
        Station.is_deleted == False
    ).count()
    
    # If checking existing, we're checking if they can add one more
    if check_existing:
        current_count += 1
    
    return check_plan_limit(subscription, "stations", current_count, db)


def enforce_user_limit(
    company_id: int,
    db: Session,
    check_existing: bool = True
) -> tuple[bool, Optional[str]]:
    """
    Enforce user limit for a company
    Returns: (is_allowed, error_message)
    """
    subscription = db.query(Subscription).filter(Subscription.company_id == company_id).first()
    
    if not subscription:
        return False, "No active subscription found"
    
    # Get current user count
    current_count = db.query(User).filter(
        User.company_id == company_id,
        User.is_deleted == False
    ).count()
    
    # If checking existing, we're checking if they can add one more
    if check_existing:
        current_count += 1
    
    return check_plan_limit(subscription, "users", current_count, db)


def require_active_subscription(company_id: int, db: Session) -> Subscription:
    """
    Require an active subscription, raise HTTPException if not found or inactive
    """
    subscription = db.query(Subscription).filter(Subscription.company_id == company_id).first()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No subscription found. Please subscribe to a plan to continue."
        )
    
    if not check_subscription_status(subscription):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Subscription is {subscription.status.value}. Please renew your subscription to continue."
        )
    
    return subscription


def get_plan_features(subscription: Optional[Subscription]) -> list[str]:
    """Get list of features available in the current plan"""
    if not subscription or not subscription.plan:
        return []
    
    return subscription.plan.features if subscription.plan.features else []


def has_feature(subscription: Optional[Subscription], feature_name: str) -> bool:
    """Check if subscription plan includes a specific feature"""
    features = get_plan_features(subscription)
    return feature_name in features



