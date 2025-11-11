"""
Tax Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.tax import TaxCode
from app.models.user import UserRole
from app.schemas.tax import TaxCreate, TaxUpdate, TaxResponse
from app.utils.security import check_permission

router = APIRouter()

@router.get("/", response_model=List[TaxResponse])
def get_taxes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    taxes = db.query(TaxCode).offset(skip).limit(limit).all()
    return taxes

@router.get("/{tax_id}", response_model=TaxResponse)
def get_tax(tax_id: int, db: Session = Depends(get_db)):
    tax = db.query(TaxCode).filter(TaxCode.id == tax_id).first()
    if not tax:
        raise HTTPException(status_code=404, detail="Tax not found")
    return tax

@router.post("/", response_model=TaxResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def create_tax(tax: TaxCreate, db: Session = Depends(get_db)):
    tax_data = tax.dict()
    tax_data['company_id'] = 1
    db_tax = TaxCode(**tax_data)
    db.add(db_tax)
    db.commit()
    db.refresh(db_tax)
    return db_tax

@router.put("/{tax_id}", response_model=TaxResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def update_tax(tax_id: int, tax: TaxUpdate, db: Session = Depends(get_db)):
    db_tax = db.query(TaxCode).filter(TaxCode.id == tax_id).first()
    if not db_tax:
        raise HTTPException(status_code=404, detail="Tax not found")
    
    for key, value in tax.dict(exclude_unset=True).items():
        setattr(db_tax, key, value)
    
    db.commit()
    db.refresh(db_tax)
    return db_tax

@router.delete("/{tax_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_tax(tax_id: int, db: Session = Depends(get_db)):
    db_tax = db.query(TaxCode).filter(TaxCode.id == tax_id).first()
    if not db_tax:
        raise HTTPException(status_code=404, detail="Tax not found")
    
    db.delete(db_tax)
    db.commit()
    return {"message": "Tax deleted"}














