"""
Shift Management Models
24-hour operation support with cashier sessions
"""
from sqlalchemy import Column, Integer, String, Date, DateTime, Time, Boolean, Numeric, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from decimal import Decimal
from app.models.base import BaseModel

class ShiftTemplate(BaseModel):
    """Shift template (e.g., Morning, Evening, Night)"""
    __tablename__ = "shift_templates"

    name = Column(String(50), nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    is_cross_midnight = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    shifts = relationship("Shift", back_populates="template")

class Shift(BaseModel):
    """Daily shift instance"""
    __tablename__ = "shifts"

    shift_template_id = Column(Integer, ForeignKey("shift_templates.id"), nullable=False)
    station_id = Column(Integer, ForeignKey("station.id"), nullable=False)
    shift_date = Column(Date, nullable=False)
    actual_start_time = Column(DateTime)
    actual_end_time = Column(DateTime)
    status = Column(String(20), default="SCHEDULED", nullable=False)  # SCHEDULED, ACTIVE, CLOSED

    # Relationships
    template = relationship("ShiftTemplate", back_populates="shifts")
    station = relationship("Station", back_populates="shifts")
    sessions = relationship("ShiftSession", back_populates="shift", cascade="all, delete-orphan")

class ShiftSession(BaseModel):
    """Cashier shift session"""
    __tablename__ = "shift_sessions"

    shift_id = Column(Integer, ForeignKey("shifts.id"), nullable=False)
    cashier_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    station_id = Column(Integer, ForeignKey("station.id"), nullable=False)
    
    opened_at = Column(DateTime, default=func.now(), nullable=False)
    closed_at = Column(DateTime)
    closed_by = Column(Integer, ForeignKey("users.id"))
    
    opening_cash = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    closing_cash = Column(Numeric(15, 2))
    cash_variance = Column(Numeric(15, 2))
    
    total_sales = Column(Numeric(15, 2), default=Decimal("0.00"))
    total_cash_sales = Column(Numeric(15, 2), default=Decimal("0.00"))
    total_non_cash_sales = Column(Numeric(15, 2), default=Decimal("0.00"))
    total_liters = Column(Numeric(15, 2), default=Decimal("0.00"))
    
    session_status = Column(String(20), default="OPEN", nullable=False)  # OPEN, CLOSED, FORCE_CLOSED
    notes = Column(Text)

    # Relationships
    shift = relationship("Shift", back_populates="sessions")
    cashier = relationship("User", foreign_keys=[cashier_id], backref="cashier_sessions")
    closer = relationship("User", foreign_keys=[closed_by], backref="closed_sessions")
    station = relationship("Station", back_populates="shift_sessions")
    sales = relationship("NozzleSale", back_populates="shift_session")
    tank_dips = relationship("TankDip", back_populates="shift_session")
    invoices = relationship("Invoice", back_populates="shift_session")

