"""
Station Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.station import Station
from app.models.user import User, UserRole
from app.schemas.station import StationCreate, StationUpdate, StationResponse
from app.utils.security import check_permission, get_current_active_user
from app.utils.auto_numbering import generate_station_number

router = APIRouter()

@router.get("/", response_model=List[StationResponse])
def get_stations(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all stations"""
    stations = db.query(Station).filter(Station.company_id == current_user.company_id).offset(skip).limit(limit).all()
    return stations

@router.get("/{station_id}", response_model=StationResponse)
def get_station(
    station_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get station by ID"""
    station = db.query(Station).filter(
        Station.id == station_id,
        Station.company_id == current_user.company_id
    ).first()
    if not station:
        raise HTTPException(status_code=404, detail="Station not found")
    return station

@router.post("/", response_model=StationResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def create_station(
    station: StationCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create new station (Admin only)"""
    try:
        station_data = station.dict()
        
        # Auto-generate station number if not provided
        if not station_data.get('station_number'):
            station_data['station_number'] = generate_station_number(db, current_user.company_id)
        station_data['company_id'] = current_user.company_id
        
        # Map address to address_line1
        if 'address' in station_data:
            station_data['address_line1'] = station_data.pop('address')
        
        db_station = Station(**station_data)
        db.add(db_station)
        db.commit()
        db.refresh(db_station)
        return db_station
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Failed to create station: {str(e)}")

@router.put("/{station_id}", response_model=StationResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def update_station(station_id: int, station: StationUpdate, db: Session = Depends(get_db)):
    """Update station (Admin only)"""
    db_station = db.query(Station).filter(Station.id == station_id).first()
    if not db_station:
        raise HTTPException(status_code=404, detail="Station not found")
    
    for key, value in station.dict(exclude_unset=True).items():
        setattr(db_station, key, value)
    
    db.commit()
    db.refresh(db_station)
    return db_station

@router.delete("/{station_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_station(station_id: int, db: Session = Depends(get_db)):
    """Delete station (Admin only)"""
    db_station = db.query(Station).filter(Station.id == station_id).first()
    if not db_station:
        raise HTTPException(status_code=404, detail="Station not found")
    
    db.delete(db_station)
    db.commit()
    return {"message": "Station deleted"}

