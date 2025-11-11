"""
Domain Management API
Handles custom domain setup, verification, and management
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.company import Company
from app.models.user import User
from app.utils.security import get_current_active_user, check_permission, UserRole
from app.services.domain_service import (
    set_company_domain,
    verify_company_domain,
    activate_domain,
    get_domain_resolution_target
)
from pydantic import BaseModel
from typing import Optional

router = APIRouter()


class DomainSetupRequest(BaseModel):
    domain: str


class DomainVerifyResponse(BaseModel):
    verified: bool
    message: str
    domain_status: str


@router.post("/setup", response_model=DomainVerifyResponse)
def setup_custom_domain(
    request: DomainSetupRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Setup custom domain for company
    Requires ADMIN role
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only admins can setup custom domains")
    
    if not current_user.company_id:
        raise HTTPException(status_code=400, detail="User must belong to a company")
    
    company = db.query(Company).filter(Company.id == current_user.company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    # Get platform domain for DNS verification
    platform_domain = get_domain_resolution_target()
    
    # Set and verify domain
    success, error = set_company_domain(company, request.domain, db, platform_domain)
    
    if success:
        return DomainVerifyResponse(
            verified=True,
            message="Domain verified and activated successfully",
            domain_status=company.domain_status
        )
    else:
        return DomainVerifyResponse(
            verified=False,
            message=error or "Domain verification failed",
            domain_status=company.domain_status
        )


@router.post("/verify", response_model=DomainVerifyResponse)
def verify_custom_domain(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Re-verify custom domain
    Requires ADMIN role
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only admins can verify domains")
    
    if not current_user.company_id:
        raise HTTPException(status_code=400, detail="User must belong to a company")
    
    company = db.query(Company).filter(Company.id == current_user.company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    if not company.custom_domain:
        raise HTTPException(status_code=400, detail="No custom domain set")
    
    # Get platform domain for DNS verification
    platform_domain = get_domain_resolution_target()
    
    # Verify domain
    is_verified, error = verify_company_domain(company, platform_domain)
    
    if is_verified:
        company.domain_status = "verified"
        from datetime import datetime
        company.domain_verified_at = datetime.utcnow()
        db.commit()
        
        return DomainVerifyResponse(
            verified=True,
            message="Domain verified successfully",
            domain_status=company.domain_status
        )
    else:
        company.domain_status = "failed"
        db.commit()
        
        return DomainVerifyResponse(
            verified=False,
            message=error or "Domain verification failed",
            domain_status=company.domain_status
        )


@router.post("/activate")
def activate_custom_domain(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Activate verified domain
    Requires ADMIN role
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only admins can activate domains")
    
    if not current_user.company_id:
        raise HTTPException(status_code=400, detail="User must belong to a company")
    
    company = db.query(Company).filter(Company.id == current_user.company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    if activate_domain(company, db):
        return {"message": "Domain activated successfully", "domain_status": company.domain_status}
    else:
        raise HTTPException(status_code=400, detail="Domain must be verified before activation")


@router.get("/status")
def get_domain_status(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get current domain status
    """
    if not current_user.company_id:
        raise HTTPException(status_code=400, detail="User must belong to a company")
    
    company = db.query(Company).filter(Company.id == current_user.company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    platform_domain = get_domain_resolution_target()
    
    return {
        "custom_domain": company.custom_domain,
        "domain_status": company.domain_status,
        "domain_verified_at": company.domain_verified_at.isoformat() if company.domain_verified_at else None,
        "subdomain": company.subdomain,
        "dns_instructions": {
            "cname_target": platform_domain,
            "instructions": f"Add a CNAME record pointing {company.custom_domain} to {platform_domain}"
        } if company.custom_domain else None
    }


