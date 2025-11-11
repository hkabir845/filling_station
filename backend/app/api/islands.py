"""
Island Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from app.database import get_db
from app.models.island import Island
from app.models.station import Station
from app.models.dispenser import Dispenser
from app.models.user import User, UserRole
from app.schemas.island import IslandCreate, IslandUpdate, IslandResponse
from app.utils.security import check_permission, get_current_active_user
from app.utils.auto_numbering import generate_island_number

router = APIRouter()

@router.get("/")
def get_islands(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all islands with relationships for the company"""
    # Handle case where user might not have company_id
    company_id = current_user.company_id or 1
    islands = db.query(Island).filter(
        Island.company_id == company_id,
        Island.is_deleted == False
    ).offset(skip).limit(limit).all()
    
    result = []
    for island in islands:
        # Get station info (filter by company and not deleted)
        station = db.query(Station).filter(
            Station.id == island.station_id,
            Station.company_id == company_id,
            Station.is_deleted == False
        ).first()
        
        # Count dispensers
        dispenser_count = db.query(func.count(Dispenser.id)).filter(
            Dispenser.island_id == island.id
        ).scalar() or 0
        
        island_data = {
            "id": island.id,
            "island_code": island.island_number,  # Frontend expects island_code
            "island_number": island.island_number,
            "island_name": island.island_name,
            "station_id": island.station_id,
            "station_name": station.station_name if station else None,
            "location_description": island.location_description or "",
            "dispenser_count": dispenser_count,
            "is_active": island.is_active
        }
        result.append(island_data)
    
    return result

@router.get("/{island_id}", response_model=IslandResponse)
def get_island(island_id: int, db: Session = Depends(get_db)):
    island = db.query(Island).filter(Island.id == island_id).first()
    if not island:
        raise HTTPException(status_code=404, detail="Island not found")
    return island

@router.post("/", response_model=IslandResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def create_island(
    island: IslandCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    island_data = island.dict()
    # Auto-generate island number if not provided
    if not island_data.get('island_number'):
        island_data['island_number'] = generate_island_number(db)
    island_data['company_id'] = current_user.company_id
    db_island = Island(**island_data)
    db.add(db_island)
    db.commit()
    db.refresh(db_island)
    return db_island

@router.put("/{island_id}", response_model=IslandResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def update_island(island_id: int, island: IslandUpdate, db: Session = Depends(get_db)):
    db_island = db.query(Island).filter(Island.id == island_id).first()
    if not db_island:
        raise HTTPException(status_code=404, detail="Island not found")
    
    for key, value in island.dict(exclude_unset=True).items():
        setattr(db_island, key, value)
    
    db.commit()
    db.refresh(db_island)
    return db_island

@router.delete("/{island_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_island(island_id: int, db: Session = Depends(get_db)):
    db_island = db.query(Island).filter(Island.id == island_id).first()
    if not db_island:
        raise HTTPException(status_code=404, detail="Island not found")
    
    db.delete(db_island)
    db.commit()
    return {"message": "Island deleted"}

