"""
Meter Model (Flow Meter)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Text
from sqlalchemy.orm import relationship
from decimal import Decimal

from app.models.base import BaseModel


class Meter(BaseModel):
    """
    Meter model (Flow Meter in dispenser)
    """
    __tablename__ = "meter"
    
    # Basic Info
    meter_number = Column(String(50), nullable=False, index=True)
    meter_name = Column(String(100), nullable=False)
    
    # Current Reading
    current_reading = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)  # Total cumulative reading
    opening_reading = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)  # Opening reading
    
    # Calibration
    calibration_date = Column(String(20), nullable=True)
    calibration_factor = Column(Numeric(10, 4), default=Decimal("1.0000"), nullable=False)
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Foreign Keys
    dispenser_id = Column(Integer, ForeignKey("dispenser.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    dispenser = relationship("Dispenser", back_populates="meters")
    company = relationship("Company")
    nozzles = relationship("Nozzle", back_populates="meter", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Meter(number={self.meter_number}, reading={self.current_reading})>"

















