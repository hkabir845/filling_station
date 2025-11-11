"""
Nozzle Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.nozzle import Nozzle
from app.models.user import User, UserRole
from app.schemas.nozzle import NozzleCreate, NozzleUpdate, NozzleResponse
from app.utils.security import check_permission, get_current_active_user
from app.utils.auto_numbering import generate_nozzle_number

router = APIRouter()

@router.get("/")
def get_nozzles(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all nozzles with relationships for the company"""
    from app.models.meter import Meter
    from app.models.dispenser import Dispenser
    from app.models.island import Island
    from app.models.station import Station
    from app.models.tank import Tank
    from app.models.item import Item
    
    # Handle case where user might not have company_id
    company_id = current_user.company_id or 1
    nozzles = db.query(Nozzle).filter(
        Nozzle.company_id == company_id,
        Nozzle.is_deleted == False
    ).offset(skip).limit(limit).all()
    
    result = []
    for nozzle in nozzles:
        # Get meter info
        meter = db.query(Meter).filter(Meter.id == nozzle.meter_id).first()
        
        # Get dispenser info (from meter)
        dispenser = None
        island = None
        station = None
        if meter:
            dispenser = db.query(Dispenser).filter(Dispenser.id == meter.dispenser_id).first()
            if dispenser:
                island = db.query(Island).filter(Island.id == dispenser.island_id).first()
                if island:
                    station = db.query(Station).filter(Station.id == island.station_id).first()
        
        # Get tank and product info
        tank = db.query(Tank).filter(Tank.id == nozzle.tank_id).first()
        product = None
        if tank:
            product = db.query(Item).filter(Item.id == tank.product_id).first()
        
        nozzle_data = {
            "id": nozzle.id,
            "nozzle_number": nozzle.nozzle_number or "",
            "nozzle_name": nozzle.nozzle_name or "",
            "color_code": nozzle.color_code,
            "is_operational": nozzle.is_operational == "Y",
            
            # Meter info
            "meter_id": nozzle.meter_id,
            "meter_number": meter.meter_number if meter else None,
            "meter_name": meter.meter_name if meter else None,
            "current_reading": float(meter.current_reading) if meter and meter.current_reading is not None else 0.0,
            
            # Dispenser info
            "dispenser_id": dispenser.id if dispenser else None,
            "dispenser_number": dispenser.dispenser_number if dispenser else None,
            "dispenser_name": dispenser.dispenser_name if dispenser else None,
            
            # Island info
            "island_id": island.id if island else None,
            "island_number": island.island_number if island else None,
            "island_name": island.island_name if island else None,
            
            # Station info
            "station_id": station.id if station else None,
            "station_number": station.station_number if station else None,
            "station_name": station.station_name if station else None,
            
            # Tank info
            "tank_id": nozzle.tank_id,
            "tank_number": tank.tank_number if tank else None,
            "tank_name": tank.tank_name if tank else None,
            "current_stock": float(tank.current_stock) if tank and tank.current_stock is not None else 0.0,
            "tank_capacity": float(tank.capacity) if tank and tank.capacity is not None else 0.0,
            
            # Product info
            "product_id": tank.product_id if tank else None,
            "product_name": product.name if product else None,
            "product_price": float(product.unit_price) if product and product.unit_price is not None else 0.0,
            "unit_price": float(product.unit_price) if product and product.unit_price is not None else 0.0,
            "product_unit": product.unit if product else "Liters",
            
            # For backward compatibility
            "is_active": nozzle.is_operational == "Y"
        }
        result.append(nozzle_data)
    
    return result

@router.get("/details", response_model=List[dict])
def get_nozzles_with_full_details(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all nozzles with COMPLETE hierarchy information.
    When cashier selects a nozzle, they get EVERYTHING automatically:
    - Island, Dispenser, Meter, Tank, Product, Station info
    """
    from app.models.meter import Meter
    from app.models.dispenser import Dispenser
    from app.models.island import Island
    from app.models.station import Station
    from app.models.tank import Tank
    from app.models.item import Item
    
    # Handle case where user might not have company_id
    company_id = current_user.company_id or 1
    nozzles = db.query(Nozzle).filter(
        Nozzle.company_id == company_id,
        Nozzle.is_deleted == False
    ).all()
    
    result = []
    for nozzle in nozzles:
        # Get meter info
        meter = db.query(Meter).filter(Meter.id == nozzle.meter_id).first()
        
        # Get dispenser info (from meter)
        dispenser = None
        island = None
        station = None
        if meter:
            dispenser = db.query(Dispenser).filter(Dispenser.id == meter.dispenser_id).first()
            if dispenser:
                island = db.query(Island).filter(Island.id == dispenser.island_id).first()
                if island:
                    station = db.query(Station).filter(Station.id == island.station_id).first()
        
        # Get tank and product info
        tank = db.query(Tank).filter(Tank.id == nozzle.tank_id).first()
        product = None
        if tank:
            product = db.query(Item).filter(Item.id == tank.product_id).first()
        
        # Build complete nozzle data
        nozzle_data = {
            "id": nozzle.id,
            "nozzle_number": nozzle.nozzle_number or "",
            "nozzle_name": nozzle.nozzle_name or "",
            "color_code": nozzle.color_code,
            "is_operational": nozzle.is_operational == "Y",
            
            # Meter info
            "meter_id": nozzle.meter_id,
            "meter_number": meter.meter_number if meter else None,
            "meter_name": meter.meter_name if meter else None,
            "current_reading": float(meter.current_reading) if meter and meter.current_reading is not None else 0.0,
            
            # Dispenser info
            "dispenser_id": dispenser.id if dispenser else None,
            "dispenser_number": dispenser.dispenser_number if dispenser else None,
            "dispenser_name": dispenser.dispenser_name if dispenser else None,
            
            # Island info
            "island_id": island.id if island else None,
            "island_number": island.island_number if island else None,
            "island_name": island.island_name if island else None,
            
            # Station info
            "station_id": station.id if station else None,
            "station_number": station.station_number if station else None,
            "station_name": station.station_name if station else None,
            
            # Tank info
            "tank_id": nozzle.tank_id,
            "tank_number": tank.tank_number if tank else None,
            "tank_name": tank.tank_name if tank else None,
            "current_stock": float(tank.current_stock) if tank and tank.current_stock is not None else 0.0,
            "tank_capacity": float(tank.capacity) if tank and tank.capacity is not None else 0.0,
            
            # Product info
            "product_id": tank.product_id if tank else None,
            "product_name": product.name if product else None,
            "product_price": float(product.unit_price) if product and product.unit_price is not None else 0.0,
            "product_unit": product.unit if product else "Liters",
        }
        
        result.append(nozzle_data)
    
    return result

@router.get("/{nozzle_id}", response_model=NozzleResponse)
def get_nozzle(nozzle_id: int, db: Session = Depends(get_db)):
    nozzle = db.query(Nozzle).filter(Nozzle.id == nozzle_id).first()
    if not nozzle:
        raise HTTPException(status_code=404, detail="Nozzle not found")
    return nozzle

@router.post("/", response_model=NozzleResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def create_nozzle(
    nozzle: NozzleCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new nozzle with auto-generated number synced to meter"""
    nozzle_data = nozzle.dict()
    
    # Auto-generate nozzle number based on meter_id
    if not nozzle_data.get('nozzle_number'):
        meter_id = nozzle_data.get('meter_id')
        nozzle_data['nozzle_number'] = generate_nozzle_number(db, meter_id)
    
    nozzle_data['company_id'] = current_user.company_id
    db_nozzle = Nozzle(**nozzle_data)
    db.add(db_nozzle)
    db.commit()
    db.refresh(db_nozzle)
    return db_nozzle

@router.put("/{nozzle_id}", response_model=NozzleResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def update_nozzle(nozzle_id: int, nozzle: NozzleUpdate, db: Session = Depends(get_db)):
    db_nozzle = db.query(Nozzle).filter(Nozzle.id == nozzle_id).first()
    if not db_nozzle:
        raise HTTPException(status_code=404, detail="Nozzle not found")
    
    for key, value in nozzle.dict(exclude_unset=True).items():
        setattr(db_nozzle, key, value)
    
    db.commit()
    db.refresh(db_nozzle)
    return db_nozzle

@router.delete("/{nozzle_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_nozzle(nozzle_id: int, db: Session = Depends(get_db)):
    db_nozzle = db.query(Nozzle).filter(Nozzle.id == nozzle_id).first()
    if not db_nozzle:
        raise HTTPException(status_code=404, detail="Nozzle not found")
    
    db.delete(db_nozzle)
    db.commit()
    return {"message": "Nozzle deleted"}

