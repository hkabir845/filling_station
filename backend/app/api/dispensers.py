"""
Dispenser Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from app.database import get_db
from app.models.dispenser import Dispenser
from app.models.island import Island
from app.models.station import Station
from app.models.meter import Meter
from app.models.user import User, UserRole
from app.schemas.dispenser import DispenserCreate, DispenserUpdate, DispenserResponse
from app.utils.security import check_permission, get_current_active_user
from app.utils.auto_numbering import generate_dispenser_number

router = APIRouter()

@router.get("/")
def get_dispensers(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all dispensers with relationships for the company"""
    # Handle case where user might not have company_id
    company_id = current_user.company_id or 1
    dispensers = db.query(Dispenser).filter(
        Dispenser.company_id == company_id,
        Dispenser.is_deleted == False
    ).offset(skip).limit(limit).all()
    
    result = []
    for dispenser in dispensers:
        # Get island info
        island = db.query(Island).filter(Island.id == dispenser.island_id).first()
        
        # Get station from island (filter by company and not deleted)
        station = None
        if island:
            station = db.query(Station).filter(
                Station.id == island.station_id,
                Station.company_id == company_id,
                Station.is_deleted == False
            ).first()
        
        # Count meters
        meter_count = db.query(func.count(Meter.id)).filter(
            Meter.dispenser_id == dispenser.id
        ).scalar() or 0
        
        dispenser_data = {
            "id": dispenser.id,
            "dispenser_code": dispenser.dispenser_number,  # Frontend expects dispenser_code
            "dispenser_number": dispenser.dispenser_number,
            "dispenser_name": dispenser.dispenser_name,
            "island_id": dispenser.island_id,
            "island_name": island.island_name if island else None,
            "station_name": station.station_name if station else None,
            "manufacturer": dispenser.manufacturer or "",
            "model": dispenser.model or "",
            "serial_number": dispenser.serial_number or "",
            "meter_count": meter_count,
            "is_active": dispenser.is_active
        }
        result.append(dispenser_data)
    
    return result

@router.get("/{dispenser_id}", response_model=DispenserResponse)
def get_dispenser(dispenser_id: int, db: Session = Depends(get_db)):
    dispenser = db.query(Dispenser).filter(Dispenser.id == dispenser_id).first()
    if not dispenser:
        raise HTTPException(status_code=404, detail="Dispenser not found")
    return dispenser

@router.post("/", response_model=DispenserResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def create_dispenser(
    dispenser: DispenserCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    dispenser_data = dispenser.dict()
    # Auto-generate dispenser number if not provided
    if not dispenser_data.get('dispenser_number'):
        dispenser_data['dispenser_number'] = generate_dispenser_number(db)
    dispenser_data['company_id'] = current_user.company_id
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

