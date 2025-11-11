"""
Shift Management API - 24-Hour Operation Support
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from decimal import Decimal
from app.database import get_db
from app.models.shift import ShiftTemplate, Shift, ShiftSession
from app.models.user import UserRole
from app.schemas.shift import (
    ShiftTemplateCreate, ShiftTemplateUpdate, ShiftTemplateResponse,
    ShiftCreate, ShiftUpdate, ShiftResponse,
    ShiftSessionCreate, ShiftSessionClose, ShiftSessionResponse, ShiftReport
)
from app.utils.security import check_permission, get_current_user

router = APIRouter()

# ============ Shift Templates ============
@router.get("/templates", response_model=List[ShiftTemplateResponse])
def get_shift_templates(db: Session = Depends(get_db)):
    templates = db.query(ShiftTemplate).all()
    return templates

@router.post("/templates", response_model=ShiftTemplateResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def create_shift_template(template: ShiftTemplateCreate, db: Session = Depends(get_db)):
    db_template = ShiftTemplate(**template.dict())
    db.add(db_template)
    db.commit()
    db.refresh(db_template)
    return db_template

# ============ Shifts (Daily Instances) ============
@router.get("/", response_model=List[ShiftResponse])
def get_shifts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    shifts = db.query(Shift).offset(skip).limit(limit).all()
    return shifts

@router.post("/", response_model=ShiftResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def create_shift(shift: ShiftCreate, db: Session = Depends(get_db)):
    db_shift = Shift(**shift.dict())
    db.add(db_shift)
    db.commit()
    db.refresh(db_shift)
    return db_shift

# ============ Shift Sessions (Cashier) ============
@router.post("/sessions/open", response_model=ShiftSessionResponse)
def open_shift_session(session: ShiftSessionCreate, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Open a new shift session for cashier"""
    # Check if cashier already has an open session
    existing = db.query(ShiftSession).filter(
        ShiftSession.cashier_id == current_user.id,
        ShiftSession.session_status == "OPEN"
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Cashier already has an open shift session")
    
    db_session = ShiftSession(**session.dict())
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session

@router.post("/sessions/{session_id}/close", response_model=ShiftSessionResponse)
def close_shift_session(session_id: int, close_data: ShiftSessionClose, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Close a shift session"""
    db_session = db.query(ShiftSession).filter(ShiftSession.id == session_id).first()
    if not db_session:
        raise HTTPException(status_code=404, detail="Shift session not found")
    
    if db_session.session_status != "OPEN":
        raise HTTPException(status_code=400, detail="Shift session already closed")
    
    # Calculate variance
    expected_cash = db_session.opening_cash + (db_session.total_cash_sales or Decimal("0.00"))
    cash_variance = close_data.closing_cash - expected_cash
    
    db_session.closed_at = datetime.now()
    db_session.closed_by = current_user.id
    db_session.closing_cash = close_data.closing_cash
    db_session.cash_variance = cash_variance
    db_session.session_status = "CLOSED"
    db_session.notes = close_data.notes
    
    db.commit()
    db.refresh(db_session)
    return db_session

@router.get("/sessions/{session_id}", response_model=ShiftSessionResponse)
def get_shift_session(session_id: int, db: Session = Depends(get_db)):
    session = db.query(ShiftSession).filter(ShiftSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Shift session not found")
    return session

@router.get("/sessions/{session_id}/report", response_model=ShiftReport)
def get_shift_report(session_id: int, db: Session = Depends(get_db)):
    """Get comprehensive shift closure report"""
    session = db.query(ShiftSession).filter(ShiftSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Shift session not found")
    
    # TODO: Build comprehensive report with sales by product, nozzle, meter readings, dips
    report = {
        "session_id": session.id,
        "shift_date": session.shift.shift_date if session.shift else None,
        "cashier_name": f"{session.cashier.first_name} {session.cashier.last_name}" if session.cashier else "Unknown",
        "station_name": session.station.station_name if session.station else "Unknown",
        "opened_at": session.opened_at,
        "closed_at": session.closed_at,
        "opening_cash": session.opening_cash,
        "closing_cash": session.closing_cash,
        "cash_variance": session.cash_variance,
        "total_sales": session.total_sales or Decimal("0.00"),
        "total_cash_sales": session.total_cash_sales or Decimal("0.00"),
        "total_non_cash_sales": session.total_non_cash_sales or Decimal("0.00"),
        "total_liters": session.total_liters or Decimal("0.00"),
        "sales_by_product": [],
        "sales_by_nozzle": [],
        "meter_readings": [],
        "tank_dips": []
    }
    
    return report














