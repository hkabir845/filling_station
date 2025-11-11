"""
Island Model (Pump Island)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class Island(BaseModel):
    """
    Island model (Pump Island)
    """
    __tablename__ = "island"
    
    # Basic Info
    island_number = Column(String(50), nullable=False, index=True)
    island_name = Column(String(100), nullable=False)
    
    # Location in station
    location_description = Column(String(200), nullable=True)
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Foreign Keys
    station_id = Column(Integer, ForeignKey("station.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    station = relationship("Station", back_populates="islands")
    company = relationship("Company")
    dispensers = relationship("Dispenser", back_populates="island", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Island(number={self.island_number}, name={self.island_name})>"

















