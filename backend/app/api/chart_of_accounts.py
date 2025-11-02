"""
Chart of Accounts API - QuickBooks Style
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.chart_of_accounts import ChartOfAccount
from app.models.user import UserRole
from app.schemas.chart_of_accounts import ChartOfAccountCreate, ChartOfAccountUpdate, ChartOfAccountResponse
from app.utils.security import check_permission

router = APIRouter()

@router.get("/", response_model=List[ChartOfAccountResponse])
def get_accounts(skip: int = 0, limit: int = 500, db: Session = Depends(get_db)):
    accounts = db.query(ChartOfAccount).offset(skip).limit(limit).all()
    return accounts

@router.get("/{account_id}", response_model=ChartOfAccountResponse)
def get_account(account_id: int, db: Session = Depends(get_db)):
    account = db.query(ChartOfAccount).filter(ChartOfAccount.id == account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account

@router.post("/", response_model=ChartOfAccountResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def create_account(account: ChartOfAccountCreate, db: Session = Depends(get_db)):
    # Check if account code exists
    existing = db.query(ChartOfAccount).filter(ChartOfAccount.account_code == account.account_code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Account code already exists")
    
    account_data = account.dict()
    account_data['company_id'] = 1
    account_data['current_balance'] = account_data.get('opening_balance', 0)
    db_account = ChartOfAccount(**account_data)
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account

@router.put("/{account_id}", response_model=ChartOfAccountResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def update_account(account_id: int, account: ChartOfAccountUpdate, db: Session = Depends(get_db)):
    db_account = db.query(ChartOfAccount).filter(ChartOfAccount.id == account_id).first()
    if not db_account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    for key, value in account.dict(exclude_unset=True).items():
        setattr(db_account, key, value)
    
    db.commit()
    db.refresh(db_account)
    return db_account

@router.delete("/{account_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_account(account_id: int, db: Session = Depends(get_db)):
    db_account = db.query(ChartOfAccount).filter(ChartOfAccount.id == account_id).first()
    if not db_account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    db.delete(db_account)
    db.commit()
    return {"message": "Account deleted"}



