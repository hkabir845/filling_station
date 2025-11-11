"""
Meter Reading Model (for real-time tracking)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, DateTime
from sqlalchemy.orm import relationship
from decimal import Decimal
from datetime import datetime

from app.models.base import BaseModel


class MeterReading(BaseModel):
    """
    Meter Reading model - Real-time tracking of meter readings
    """
    __tablename__ = "meter_reading"
    
    # Nozzle & Meter
    nozzle_id = Column(Integer, ForeignKey("nozzle.id"), nullable=False)
    meter_id = Column(Integer, ForeignKey("meter.id"), nullable=False)
    
    # Reading
    reading = Column(Numeric(15, 2), nullable=False)
    reading_datetime = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Recorded by
    recorded_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    nozzle = relationship("Nozzle", back_populates="readings")
    meter = relationship("Meter")
    recorded_by = relationship("User")
    company = relationship("Company")
    
    def __repr__(self):
        return f"<MeterReading(nozzle={self.nozzle_id}, reading={self.reading}, time={self.reading_datetime})>"

















