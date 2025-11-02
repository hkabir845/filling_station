"""
Payment Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.payment import Payment
from app.models.user import UserRole
from app.schemas.payment import PaymentCreate, PaymentUpdate, PaymentResponse
from app.utils.security import check_permission, get_current_user

router = APIRouter()

@router.get("/", response_model=List[PaymentResponse])
def get_payments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    payments = db.query(Payment).offset(skip).limit(limit).all()
    return payments

@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(payment_id: int, db: Session = Depends(get_db)):
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment

@router.post("/", response_model=PaymentResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
def create_payment(payment: PaymentCreate, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    payment_data = payment.dict()
    payment_data['company_id'] = 1
    payment_data['created_by'] = current_user.id
    db_payment = Payment(**payment_data)
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    return db_payment

@router.put("/{payment_id}", response_model=PaymentResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def update_payment(payment_id: int, payment: PaymentUpdate, db: Session = Depends(get_db)):
    db_payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not db_payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    for key, value in payment.dict(exclude_unset=True).items():
        setattr(db_payment, key, value)
    
    db.commit()
    db.refresh(db_payment)
    return db_payment

@router.delete("/{payment_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_payment(payment_id: int, db: Session = Depends(get_db)):
    db_payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not db_payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    db.delete(db_payment)
    db.commit()
    return {"message": "Payment deleted"}



