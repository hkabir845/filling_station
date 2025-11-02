"""
Bill (Purchase) Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.bill import Bill, BillLineItem
from app.models.user import UserRole
from app.schemas.bill import BillCreate, BillUpdate, BillResponse
from app.utils.security import check_permission, get_current_user

router = APIRouter()

@router.get("/", response_model=List[BillResponse])
def get_bills(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    bills = db.query(Bill).offset(skip).limit(limit).all()
    return bills

@router.get("/{bill_id}", response_model=BillResponse)
def get_bill(bill_id: int, db: Session = Depends(get_db)):
    bill = db.query(Bill).filter(Bill.id == bill_id).first()
    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")
    return bill

@router.post("/", response_model=BillResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def create_bill(bill: BillCreate, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    bill_data = bill.dict(exclude={'lines'})
    bill_data['company_id'] = 1
    bill_data['created_by'] = current_user.id
    bill_data['status'] = 'OPEN'
    bill_data['balance_due'] = bill_data['total_amount']
    db_bill = Bill(**bill_data)
    db.add(db_bill)
    db.flush()
    
    # Add lines
    for line in bill.lines:
        line_data = line.dict()
        line_data['bill_id'] = db_bill.id
        db_line = BillLineItem(**line_data)
        db.add(db_line)
    
    db.commit()
    db.refresh(db_bill)
    return db_bill

@router.put("/{bill_id}", response_model=BillResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def update_bill(bill_id: int, bill: BillUpdate, db: Session = Depends(get_db)):
    db_bill = db.query(Bill).filter(Bill.id == bill_id).first()
    if not db_bill:
        raise HTTPException(status_code=404, detail="Bill not found")
    
    for key, value in bill.dict(exclude_unset=True).items():
        setattr(db_bill, key, value)
    
    db.commit()
    db.refresh(db_bill)
    return db_bill

@router.delete("/{bill_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_bill(bill_id: int, db: Session = Depends(get_db)):
    db_bill = db.query(Bill).filter(Bill.id == bill_id).first()
    if not db_bill:
        raise HTTPException(status_code=404, detail="Bill not found")
    
    db.delete(db_bill)
    db.commit()
    return {"message": "Bill deleted"}



