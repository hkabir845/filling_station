"""
Island Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.island import Island
from app.models.user import UserRole
from app.schemas.island import IslandCreate, IslandUpdate, IslandResponse
from app.utils.security import check_permission
from app.utils.auto_numbering import generate_island_number

router = APIRouter()

@router.get("/", response_model=List[IslandResponse])
def get_islands(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    islands = db.query(Island).offset(skip).limit(limit).all()
    return islands

@router.get("/{island_id}", response_model=IslandResponse)
def get_island(island_id: int, db: Session = Depends(get_db)):
    island = db.query(Island).filter(Island.id == island_id).first()
    if not island:
        raise HTTPException(status_code=404, detail="Island not found")
    return island

@router.post("/", response_model=IslandResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def create_island(island: IslandCreate, db: Session = Depends(get_db)):
    island_data = island.dict()
    # Auto-generate island number if not provided
    if not island_data.get('island_number'):
        island_data['island_number'] = generate_island_number(db)
    island_data['company_id'] = 1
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

