"""
Bank Account API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.bank_account import BankAccount
from app.models.user import UserRole
from app.schemas.bank_account import BankAccountCreate, BankAccountUpdate, BankAccountResponse
from app.utils.security import check_permission

router = APIRouter()

@router.get("/", response_model=List[BankAccountResponse])
def get_bank_accounts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    accounts = db.query(BankAccount).offset(skip).limit(limit).all()
    return accounts

@router.get("/{account_id}", response_model=BankAccountResponse)
def get_bank_account(account_id: int, db: Session = Depends(get_db)):
    account = db.query(BankAccount).filter(BankAccount.id == account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Bank account not found")
    return account

@router.post("/", response_model=BankAccountResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def create_bank_account(account: BankAccountCreate, db: Session = Depends(get_db)):
    account_data = account.dict()
    account_data['company_id'] = 1
    account_data['current_balance'] = account_data.get('opening_balance', 0)
    db_account = BankAccount(**account_data)
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account

@router.put("/{account_id}", response_model=BankAccountResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def update_bank_account(account_id: int, account: BankAccountUpdate, db: Session = Depends(get_db)):
    db_account = db.query(BankAccount).filter(BankAccount.id == account_id).first()
    if not db_account:
        raise HTTPException(status_code=404, detail="Bank account not found")
    
    for key, value in account.dict(exclude_unset=True).items():
        setattr(db_account, key, value)
    
    db.commit()
    db.refresh(db_account)
    return db_account

@router.delete("/{account_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_bank_account(account_id: int, db: Session = Depends(get_db)):
    db_account = db.query(BankAccount).filter(BankAccount.id == account_id).first()
    if not db_account:
        raise HTTPException(status_code=404, detail="Bank account not found")
    
    db.delete(db_account)
    db.commit()
    return {"message": "Bank account deleted"}














