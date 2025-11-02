"""
Dispenser Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.dispenser import Dispenser
from app.models.user import UserRole
from app.schemas.dispenser import DispenserCreate, DispenserUpdate, DispenserResponse
from app.utils.security import check_permission
from app.utils.auto_numbering import generate_dispenser_number

router = APIRouter()

@router.get("/", response_model=List[DispenserResponse])
def get_dispensers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    dispensers = db.query(Dispenser).offset(skip).limit(limit).all()
    return dispensers

@router.get("/{dispenser_id}", response_model=DispenserResponse)
def get_dispenser(dispenser_id: int, db: Session = Depends(get_db)):
    dispenser = db.query(Dispenser).filter(Dispenser.id == dispenser_id).first()
    if not dispenser:
        raise HTTPException(status_code=404, detail="Dispenser not found")
    return dispenser

@router.post("/", response_model=DispenserResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def create_dispenser(dispenser: DispenserCreate, db: Session = Depends(get_db)):
    dispenser_data = dispenser.dict()
    # Auto-generate dispenser number if not provided
    if not dispenser_data.get('dispenser_number'):
        dispenser_data['dispenser_number'] = generate_dispenser_number(db)
    dispenser_data['company_id'] = 1
    db_dispenser = Dispenser(**dispenser_data)
    db.add(db_dispenser)
    db.commit()
    db.refresh(db_dispenser)
    return db_dispenser

@router.put("/{dispenser_id}", response_model=DispenserResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def update_dispenser(dispenser_id: int, dispenser: DispenserUpdate, db: Session = Depends(get_db)):
    db_dispenser = db.query(Dispenser).filter(Dispenser.id == dispenser_id).first()
    if not db_dispenser:
        raise HTTPException(status_code=404, detail="Dispenser not found")
    
    for key, value in dispenser.dict(exclude_unset=True).items():
        setattr(db_dispenser, key, value)
    
    db.commit()
    db.refresh(db_dispenser)
    return db_dispenser

@router.delete("/{dispenser_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_dispenser(dispenser_id: int, db: Session = Depends(get_db)):
    db_dispenser = db.query(Dispenser).filter(Dispenser.id == dispenser_id).first()
    if not db_dispenser:
        raise HTTPException(status_code=404, detail="Dispenser not found")
    
    db.delete(db_dispenser)
    db.commit()
    return {"message": "Dispenser deleted"}

