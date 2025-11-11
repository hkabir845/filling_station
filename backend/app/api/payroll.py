"""
Payroll Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.payroll import Payroll
from app.models.user import UserRole
from app.schemas.payroll import PayrollCreate, PayrollUpdate, PayrollResponse
from app.utils.security import check_permission

router = APIRouter()

@router.get("/", response_model=List[PayrollResponse])
def get_payrolls(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    payrolls = db.query(Payroll).offset(skip).limit(limit).all()
    return payrolls

@router.get("/{payroll_id}", response_model=PayrollResponse)
def get_payroll(payroll_id: int, db: Session = Depends(get_db)):
    payroll = db.query(Payroll).filter(Payroll.id == payroll_id).first()
    if not payroll:
        raise HTTPException(status_code=404, detail="Payroll not found")
    return payroll

@router.post("/", response_model=PayrollResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def create_payroll(payroll: PayrollCreate, db: Session = Depends(get_db)):
    payroll_data = payroll.dict()
    payroll_data['company_id'] = 1
    db_payroll = Payroll(**payroll_data)
    db.add(db_payroll)
    db.commit()
    db.refresh(db_payroll)
    return db_payroll

@router.put("/{payroll_id}", response_model=PayrollResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def update_payroll(payroll_id: int, payroll: PayrollUpdate, db: Session = Depends(get_db)):
    db_payroll = db.query(Payroll).filter(Payroll.id == payroll_id).first()
    if not db_payroll:
        raise HTTPException(status_code=404, detail="Payroll not found")
    
    for key, value in payroll.dict(exclude_unset=True).items():
        setattr(db_payroll, key, value)
    
    db.commit()
    db.refresh(db_payroll)
    return db_payroll

@router.delete("/{payroll_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_payroll(payroll_id: int, db: Session = Depends(get_db)):
    db_payroll = db.query(Payroll).filter(Payroll.id == payroll_id).first()
    if not db_payroll:
        raise HTTPException(status_code=404, detail="Payroll not found")
    
    db.delete(db_payroll)
    db.commit()
    return {"message": "Payroll deleted"}














