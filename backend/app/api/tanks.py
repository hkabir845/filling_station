"""
Tank Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.tank import Tank
from app.models.station import Station
from app.models.item import Item
from app.models.user import User, UserRole
from app.schemas.tank import TankCreate, TankUpdate, TankResponse
from app.utils.security import check_permission, get_current_active_user
from app.utils.auto_numbering import generate_tank_number

router = APIRouter()

@router.get("/", response_model=List[TankResponse])
def get_tanks(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all tanks with station and product names"""
    # Handle case where user might not have company_id
    company_id = current_user.company_id or 1
    tanks = db.query(Tank).filter(
        Tank.company_id == company_id,
        Tank.is_deleted == False
    ).offset(skip).limit(limit).all()
    
    # Enrich with station and product names
    result = []
    for tank in tanks:
        station = db.query(Station).filter(
            Station.id == tank.station_id,
            Station.company_id == company_id,
            Station.is_deleted == False
        ).first()
        product = db.query(Item).filter(
            Item.id == tank.product_id,
            Item.company_id == company_id,
            Item.is_deleted == False
        ).first()
        
        tank_dict = {
            "id": tank.id,
            "tank_number": tank.tank_number,
            "tank_name": tank.tank_name,
            "station_id": tank.station_id,
            "station_name": station.station_name if station else None,
            "product_id": tank.product_id,
            "product_name": product.name if product else None,
            "capacity": float(tank.capacity) if tank.capacity is not None else 0.0,
            "current_stock": float(tank.current_stock) if tank.current_stock is not None else 0.0,
            "reorder_level": float(tank.min_level) if tank.min_level is not None else 0.0,
            "unit_of_measure": "Liters",
            "is_active": bool(tank.is_active) if hasattr(tank, 'is_active') else True,
            "created_at": tank.created_at,
            "updated_at": tank.updated_at,
        }
        result.append(tank_dict)
    
    return result

@router.get("/{tank_id}", response_model=TankResponse)
def get_tank(
    tank_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a single tank by ID"""
    company_id = current_user.company_id or 1
    tank = db.query(Tank).filter(
        Tank.id == tank_id,
        Tank.company_id == company_id
    ).first()
    if not tank:
        raise HTTPException(status_code=404, detail="Tank not found")
    
    # Enrich with station and product names
    station = db.query(Station).filter(Station.id == tank.station_id).first()
    product = db.query(Item).filter(Item.id == tank.product_id).first()
    
    result = {
        "id": tank.id,
        "tank_number": tank.tank_number,
        "tank_name": tank.tank_name,
        "station_id": tank.station_id,
        "station_name": station.station_name if station else None,
        "product_id": tank.product_id,
        "product_name": product.name if product else None,
        "capacity": float(tank.capacity) if tank.capacity is not None else 0.0,
        "current_stock": float(tank.current_stock) if tank.current_stock is not None else 0.0,
        "reorder_level": float(tank.min_level) if tank.min_level is not None else 0.0,
        "unit_of_measure": "Liters",
        "is_active": bool(tank.is_active) if hasattr(tank, 'is_active') else True,
        "created_at": tank.created_at,
        "updated_at": tank.updated_at,
    }
    
    return result

@router.post("/", response_model=TankResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def create_tank(
    tank: TankCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new tank"""
    try:
        # Auto-generate tank number
        tank_number = generate_tank_number(db, current_user.company_id)
        
        # Create tank with min_level instead of min_stock_level
        db_tank = Tank(
            tank_number=tank_number,
            tank_name=tank.tank_name,
            station_id=tank.station_id,
            product_id=tank.product_id,
            capacity=tank.capacity,
            current_stock=tank.current_stock,
            min_level=tank.min_stock_level,
            is_active=1,
            company_id=current_user.company_id
        )
        
        db.add(db_tank)
        db.commit()
        db.refresh(db_tank)
        
        # Return with enriched data
        result = {
            "id": db_tank.id,
            "tank_number": db_tank.tank_number,
            "tank_name": db_tank.tank_name,
            "station_id": db_tank.station_id,
            "product_id": db_tank.product_id,
            "capacity": db_tank.capacity,
            "current_stock": db_tank.current_stock,
            "reorder_level": db_tank.min_level,
            "unit_of_measure": "Liters",
            "is_active": bool(db_tank.is_active),
            "created_at": db_tank.created_at,
            "updated_at": db_tank.updated_at,
        }
        
        # Get station name
        if db_tank.station:
            result["station_name"] = db_tank.station.station_name
        
        # Get product name
        if db_tank.product:
            result["product_name"] = db_tank.product.name
        
        return result
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Failed to create tank: {str(e)}")

@router.put("/{tank_id}", response_model=TankResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def update_tank(
    tank_id: int, 
    tank: TankUpdate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a tank"""
    db_tank = db.query(Tank).filter(
        Tank.id == tank_id,
        Tank.company_id == current_user.company_id
    ).first()
    
    if not db_tank:
        raise HTTPException(status_code=404, detail="Tank not found")
    
    # Update fields, mapping min_stock_level to min_level
    update_data = tank.dict(exclude_unset=True)
    if 'min_stock_level' in update_data:
        db_tank.min_level = update_data.pop('min_stock_level')
    
    for key, value in update_data.items():
        setattr(db_tank, key, value)
    
    db.commit()
    db.refresh(db_tank)
    
    # Return with enriched data
    result = {
        "id": db_tank.id,
        "tank_number": db_tank.tank_number,
        "tank_name": db_tank.tank_name,
        "station_id": db_tank.station_id,
        "product_id": db_tank.product_id,
        "capacity": db_tank.capacity,
        "current_stock": db_tank.current_stock,
        "reorder_level": db_tank.min_level,
        "unit_of_measure": "Liters",
        "is_active": bool(db_tank.is_active),
        "created_at": db_tank.created_at,
        "updated_at": db_tank.updated_at,
    }
    
    # Get station name
    if db_tank.station:
        result["station_name"] = db_tank.station.station_name
    
    # Get product name
    if db_tank.product:
        result["product_name"] = db_tank.product.name
    
    return result

@router.delete("/{tank_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_tank(tank_id: int, db: Session = Depends(get_db)):
    db_tank = db.query(Tank).filter(Tank.id == tank_id).first()
    if not db_tank:
        raise HTTPException(status_code=404, detail="Tank not found")
    
    db.delete(db_tank)
    db.commit()
    return {"message": "Tank deleted"}

