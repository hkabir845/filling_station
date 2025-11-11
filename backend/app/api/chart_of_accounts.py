"""
Chart of Accounts API - QuickBooks Style
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from decimal import Decimal

from app.database import get_db
from app.models.chart_of_accounts import ChartOfAccount
from app.models.user import User, UserRole
from app.schemas.chart_of_accounts import ChartOfAccountCreate, ChartOfAccountUpdate, ChartOfAccountResponse
from app.utils.security import check_permission, get_current_active_user

router = APIRouter()

@router.get("/", response_model=List[ChartOfAccountResponse], dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
def get_accounts(
    skip: int = 0, 
    limit: int = 500, 
    account_type: str = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all accounts for the company"""
    query = db.query(ChartOfAccount).filter(
        ChartOfAccount.company_id == current_user.company_id,
        ChartOfAccount.is_deleted == False
    )
    
    if account_type:
        query = query.filter(ChartOfAccount.account_type == account_type)
    
    accounts = query.order_by(ChartOfAccount.account_code).offset(skip).limit(limit).all()
    return accounts

@router.get("/{account_id}", response_model=ChartOfAccountResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
def get_account(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific account"""
    account = db.query(ChartOfAccount).filter(
        ChartOfAccount.id == account_id,
        ChartOfAccount.company_id == current_user.company_id,
        ChartOfAccount.is_deleted == False
    ).first()
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    return account

@router.post("/", response_model=ChartOfAccountResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def create_account(
    account: ChartOfAccountCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new account"""
    # Check if account code exists for this company
    existing = db.query(ChartOfAccount).filter(
        ChartOfAccount.account_code == account.account_code,
        ChartOfAccount.company_id == current_user.company_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account code already exists"
        )
    
    account_data = account.dict()
    account_data['company_id'] = current_user.company_id
    account_data['current_balance'] = account_data.get('opening_balance', Decimal("0.00"))
    
    db_account = ChartOfAccount(**account_data)
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    
    return db_account

@router.put("/{account_id}", response_model=ChartOfAccountResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def update_account(
    account_id: int,
    account: ChartOfAccountUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update an account"""
    db_account = db.query(ChartOfAccount).filter(
        ChartOfAccount.id == account_id,
        ChartOfAccount.company_id == current_user.company_id,
        ChartOfAccount.is_deleted == False
    ).first()
    
    if not db_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    # Check if account code is being changed and if it conflicts
    update_data = account.dict(exclude_unset=True)
    if 'account_code' in update_data and update_data['account_code'] != db_account.account_code:
        existing = db.query(ChartOfAccount).filter(
            ChartOfAccount.account_code == update_data['account_code'],
            ChartOfAccount.company_id == current_user.company_id,
            ChartOfAccount.id != account_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Account code already exists"
            )
    
    for key, value in update_data.items():
        setattr(db_account, key, value)
    
    db.commit()
    db.refresh(db_account)
    
    return db_account

@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_account(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete an account (soft delete)"""
    db_account = db.query(ChartOfAccount).filter(
        ChartOfAccount.id == account_id,
        ChartOfAccount.company_id == current_user.company_id
    ).first()
    
    if not db_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    # Soft delete
    db_account.is_deleted = True
    db_account.is_active = False
    
    db.commit()
    
    return None





