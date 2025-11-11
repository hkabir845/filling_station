"""
Tank Dip Reading API - Stock Reconciliation
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from decimal import Decimal
from app.database import get_db
from app.models.tank_dip import TankDip
from app.models.tank import Tank
from app.models.user import UserRole
from app.schemas.tank_dip import TankDipCreate, TankDipUpdate, TankDipResponse
from app.utils.security import check_permission, get_current_user

router = APIRouter()

@router.get("/", response_model=List[TankDipResponse])
def get_tank_dips(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    dips = db.query(TankDip).offset(skip).limit(limit).all()
    return dips

@router.get("/{dip_id}", response_model=TankDipResponse)
def get_tank_dip(dip_id: int, db: Session = Depends(get_db)):
    dip = db.query(TankDip).filter(TankDip.id == dip_id).first()
    if not dip:
        raise HTTPException(status_code=404, detail="Tank dip not found")
    return dip

@router.post("/", response_model=TankDipResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def create_tank_dip(dip: TankDipCreate, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Record tank dip reading and calculate variance"""
    # Get tank
    tank = db.query(Tank).filter(Tank.id == dip.tank_id).first()
    if not tank:
        raise HTTPException(status_code=404, detail="Tank not found")
    
    # Calculate variance
    system_qty = tank.current_stock
    measured_qty = dip.measured_quantity
    variance_qty = measured_qty - system_qty
    
    # Get product price (simplified - should get from product)
    product_price = tank.product.selling_price if tank.product else Decimal("0.00")
    variance_value = variance_qty * product_price
    variance_type = "GAIN" if variance_qty > 0 else "LOSS"
    
    # Create dip record
    dip_data = dip.dict()
    dip_data['recorded_by'] = current_user.id
    dip_data['system_quantity'] = system_qty
    dip_data['variance_quantity'] = variance_qty
    dip_data['variance_value'] = variance_value
    dip_data['variance_type'] = variance_type
    dip_data['adjustment_posted'] = False
    
    db_dip = TankDip(**dip_data)
    db.add(db_dip)
    
    # Update tank stock
    tank.current_stock = measured_qty
    
    # TODO: Auto-create journal entry for gain/loss
    
    db.commit()
    db.refresh(db_dip)
    return db_dip

@router.put("/{dip_id}", response_model=TankDipResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def update_tank_dip(dip_id: int, dip: TankDipUpdate, db: Session = Depends(get_db)):
    db_dip = db.query(TankDip).filter(TankDip.id == dip_id).first()
    if not db_dip:
        raise HTTPException(status_code=404, detail="Tank dip not found")
    
    if db_dip.adjustment_posted:
        raise HTTPException(status_code=400, detail="Cannot modify dip after GL posting")
    
    for key, value in dip.dict(exclude_unset=True).items():
        setattr(db_dip, key, value)
    
    db.commit()
    db.refresh(db_dip)
    return db_dip

@router.delete("/{dip_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_tank_dip(dip_id: int, db: Session = Depends(get_db)):
    db_dip = db.query(TankDip).filter(TankDip.id == dip_id).first()
    if not db_dip:
        raise HTTPException(status_code=404, detail="Tank dip not found")
    
    if db_dip.adjustment_posted:
        raise HTTPException(status_code=400, detail="Cannot delete dip after GL posting")
    
    db.delete(db_dip)
    db.commit()
    return {"message": "Tank dip deleted"}














