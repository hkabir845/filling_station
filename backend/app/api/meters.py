"""
Meter Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.meter import Meter
from app.models.user import User, UserRole
from app.schemas.meter import MeterCreate, MeterUpdate, MeterResponse, MeterReset, MeterAdjust
from app.utils.security import check_permission, get_current_user, get_current_active_user
from app.utils.auto_numbering import generate_meter_number
from datetime import datetime

router = APIRouter()

@router.get("/", response_model=List[MeterResponse])
def get_meters(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all meters for the company"""
    meters = db.query(Meter).filter(
        Meter.company_id == current_user.company_id
    ).offset(skip).limit(limit).all()
    return meters

@router.get("/{meter_id}", response_model=MeterResponse)
def get_meter(meter_id: int, db: Session = Depends(get_db)):
    meter = db.query(Meter).filter(Meter.id == meter_id).first()
    if not meter:
        raise HTTPException(status_code=404, detail="Meter not found")
    return meter

@router.post("/", response_model=MeterResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def create_meter(
    meter: MeterCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new meter with auto-generated number"""
    meter_data = meter.dict()
    # Auto-generate meter number if not provided
    if not meter_data.get('meter_number'):
        meter_data['meter_number'] = generate_meter_number(db)
    meter_data['company_id'] = current_user.company_id
    db_meter = Meter(**meter_data)
    db.add(db_meter)
    db.commit()
    db.refresh(db_meter)
    return db_meter

@router.put("/{meter_id}", response_model=MeterResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def update_meter(meter_id: int, meter: MeterUpdate, db: Session = Depends(get_db)):
    db_meter = db.query(Meter).filter(Meter.id == meter_id).first()
    if not db_meter:
        raise HTTPException(status_code=404, detail="Meter not found")
    
    for key, value in meter.dict(exclude_unset=True).items():
        setattr(db_meter, key, value)
    
    db.commit()
    db.refresh(db_meter)
    return db_meter

@router.post("/{meter_id}/reset", response_model=MeterResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def reset_meter(meter_id: int, reset_data: MeterReset, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Reset meter reading (Admin only, audited)"""
    db_meter = db.query(Meter).filter(Meter.id == meter_id).first()
    if not db_meter:
        raise HTTPException(status_code=404, detail="Meter not found")
    
    db_meter.current_reading = reset_data.new_reading
    db_meter.last_reset_date = datetime.now()
    db_meter.last_reset_by = current_user.id
    
    db.commit()
    db.refresh(db_meter)
    return db_meter

@router.post("/{meter_id}/adjust", response_model=MeterResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def adjust_meter(meter_id: int, adjust_data: MeterAdjust, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Adjust meter reading (Admin only, audited)"""
    db_meter = db.query(Meter).filter(Meter.id == meter_id).first()
    if not db_meter:
        raise HTTPException(status_code=404, detail="Meter not found")
    
    db_meter.current_reading += adjust_data.adjustment
    
    db.commit()
    db.refresh(db_meter)
    return db_meter

@router.delete("/{meter_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_meter(meter_id: int, db: Session = Depends(get_db)):
    db_meter = db.query(Meter).filter(Meter.id == meter_id).first()
    if not db_meter:
        raise HTTPException(status_code=404, detail="Meter not found")
    
    db.delete(db_meter)
    db.commit()
    return {"message": "Meter deleted"}

