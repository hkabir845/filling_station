"""
Tank Dip Reading Model
For stock reconciliation and gain/loss tracking
"""
from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from decimal import Decimal
from app.models.base import BaseModel

class TankDip(BaseModel):
    """Tank dip reading for stock reconciliation"""
    __tablename__ = "tank_dips"

    tank_id = Column(Integer, ForeignKey("tank.id"), nullable=False)
    measured_quantity = Column(Numeric(15, 2), nullable=False)
    reading_date = Column(DateTime, default=func.now(), nullable=False)
    shift_session_id = Column(Integer, ForeignKey("shift_sessions.id"))
    recorded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    system_quantity = Column(Numeric(15, 2), nullable=False)
    variance_quantity = Column(Numeric(15, 2), nullable=False)
    variance_value = Column(Numeric(15, 2), nullable=False)
    variance_type = Column(String(10), nullable=False)  # GAIN or LOSS
    
    adjustment_posted = Column(Boolean, default=False, nullable=False)
    journal_entry_id = Column(Integer, ForeignKey("journal_entry.id"))
    
    notes = Column(Text)

    # Relationships
    tank = relationship("Tank", back_populates="dip_readings")
    shift_session = relationship("ShiftSession", back_populates="tank_dips")
    recorder = relationship("User", backref="tank_dips_recorded")
    journal_entry = relationship("JournalEntry", backref="tank_dip_adjustments")

