"""
Vendors API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User, UserRole
from app.models.vendor import Vendor
from app.schemas.vendor import VendorCreate, VendorUpdate, VendorResponse
from app.utils.security import get_current_active_user, check_permission

router = APIRouter()


def generate_vendor_number(db: Session, company_id: int) -> str:
    """Generate unique vendor number"""
    count = db.query(Vendor).filter(Vendor.company_id == company_id).count()
    return f"VEND-{count + 1:06d}"


@router.get("/", response_model=List[VendorResponse], dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def get_vendors(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all vendors for the company"""
    vendors = db.query(Vendor).filter(
        Vendor.company_id == current_user.company_id,
        Vendor.is_deleted == False
    ).offset(skip).limit(limit).all()
    
    return vendors


@router.get("/{vendor_id}", response_model=VendorResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def get_vendor(
    vendor_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific vendor"""
    vendor = db.query(Vendor).filter(
        Vendor.id == vendor_id,
        Vendor.company_id == current_user.company_id,
        Vendor.is_deleted == False
    ).first()
    
    if not vendor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor not found"
        )
    
    return vendor


@router.post("/", response_model=VendorResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def create_vendor(
    vendor_data: VendorCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new vendor"""
    vendor_number = generate_vendor_number(db, current_user.company_id)
    
    new_vendor = Vendor(
        vendor_number=vendor_number,
        company_name=vendor_data.company_name,
        first_name=vendor_data.first_name,
        last_name=vendor_data.last_name,
        display_name=vendor_data.display_name,
        email=vendor_data.email,
        phone=vendor_data.phone,
        opening_balance=vendor_data.opening_balance,
        opening_balance_date=vendor_data.opening_balance_date,
        current_balance=vendor_data.opening_balance,
        company_id=current_user.company_id
    )
    
    db.add(new_vendor)
    db.commit()
    db.refresh(new_vendor)
    
    return new_vendor


@router.put("/{vendor_id}", response_model=VendorResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def update_vendor(
    vendor_id: int,
    vendor_data: VendorUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a vendor"""
    vendor = db.query(Vendor).filter(
        Vendor.id == vendor_id,
        Vendor.company_id == current_user.company_id,
        Vendor.is_deleted == False
    ).first()
    
    if not vendor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor not found"
        )
    
    update_data = vendor_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(vendor, field, value)
    
    db.commit()
    db.refresh(vendor)
    
    return vendor


@router.delete("/{vendor_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
async def delete_vendor(
    vendor_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a vendor (soft delete)"""
    vendor = db.query(Vendor).filter(
        Vendor.id == vendor_id,
        Vendor.company_id == current_user.company_id
    ).first()
    
    if not vendor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor not found"
        )
    
    vendor.is_deleted = True
    vendor.is_active = False
    db.commit()
    
    return None








