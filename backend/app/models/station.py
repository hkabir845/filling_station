"""
Filling Station Model
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class Station(BaseModel):
    """
    Filling Station model (for multi-location support)
    """
    __tablename__ = "station"
    
    # Basic Info
    station_number = Column(String(50), unique=True, nullable=False, index=True)
    station_name = Column(String(200), nullable=False)
    
    # Location
    address_line1 = Column(String(200), nullable=True)
    address_line2 = Column(String(200), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(50), nullable=True)
    postal_code = Column(String(20), nullable=True)
    country = Column(String(50), nullable=True)
    
    # Contact
    phone = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    
    # Manager
    manager_name = Column(String(100), nullable=True)
    manager_phone = Column(String(20), nullable=True)
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company", back_populates="stations")
    islands = relationship("Island", back_populates="station", cascade="all, delete-orphan")
    tanks = relationship("Tank", back_populates="station", cascade="all, delete-orphan")
    shifts = relationship("Shift", back_populates="station", cascade="all, delete-orphan")
    shift_sessions = relationship("ShiftSession", back_populates="station", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Station(number={self.station_number}, name={self.station_name})>"




