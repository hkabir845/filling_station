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

@router.get("/")
def get_stations(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all stations for the company"""
    # Handle case where user might not have company_id
    company_id = current_user.company_id or 1
    stations = db.query(Station).filter(
        Station.company_id == company_id,
        Station.is_deleted == False
    ).offset(skip).limit(limit).all()
    
    # Return with station_code for frontend compatibility
    result = []
    for station in stations:
        station_data = {
            "id": station.id,
            "station_code": station.station_number,  # Frontend expects station_code
            "station_number": station.station_number,
            "station_name": station.station_name,
            "address_line1": station.address_line1 or "",
            "city": station.city or "",
            "state": station.state or "",
            "postal_code": station.postal_code or "",
            "phone": station.phone or "",
            "is_active": station.is_active if hasattr(station, 'is_active') else True
        }
        result.append(station_data)
    
    return result

@router.get("/{station_id}", response_model=StationResponse)
def get_station(
    station_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get station by ID"""
    # Handle case where user might not have company_id
    company_id = current_user.company_id or 1
    station = db.query(Station).filter(
        Station.id == station_id,
        Station.company_id == company_id,
        Station.is_deleted == False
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
def update_station(
    station_id: int, 
    station: StationUpdate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update station (Admin only)"""
    company_id = current_user.company_id or 1
    db_station = db.query(Station).filter(
        Station.id == station_id,
        Station.company_id == company_id,
        Station.is_deleted == False
    ).first()
    if not db_station:
        raise HTTPException(status_code=404, detail="Station not found")
    
    for key, value in station.dict(exclude_unset=True).items():
        setattr(db_station, key, value)
    
    db.commit()
    db.refresh(db_station)
    return db_station

@router.delete("/{station_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_station(
    station_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete station (Admin only) - Soft delete"""
    company_id = current_user.company_id or 1
    db_station = db.query(Station).filter(
        Station.id == station_id,
        Station.company_id == company_id,
        Station.is_deleted == False
    ).first()
    if not db_station:
        raise HTTPException(status_code=404, detail="Station not found")
    
    # Soft delete
    db_station.is_deleted = True
    db.commit()
    return {"message": "Station deleted"}

