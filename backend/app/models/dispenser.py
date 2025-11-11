"""
Dispenser Model (Fuel Dispenser)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class Dispenser(BaseModel):
    """
    Dispenser model (Fuel Dispenser/Pump)
    """
    __tablename__ = "dispenser"
    
    # Basic Info
    dispenser_number = Column(String(50), nullable=False, index=True)
    dispenser_name = Column(String(100), nullable=False)
    
    # Manufacturer Info
    manufacturer = Column(String(100), nullable=True)
    model = Column(String(100), nullable=True)
    serial_number = Column(String(100), nullable=True)
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Foreign Keys
    island_id = Column(Integer, ForeignKey("island.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    island = relationship("Island", back_populates="dispensers")
    company = relationship("Company")
    meters = relationship("Meter", back_populates="dispenser", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Dispenser(number={self.dispenser_number}, name={self.dispenser_name})>"

















