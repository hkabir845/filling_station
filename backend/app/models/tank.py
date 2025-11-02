"""
Tank Model (Storage for fuel products)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from decimal import Decimal

from app.models.base import BaseModel


class Tank(BaseModel):
    """
    Tank model for fuel storage
    """
    __tablename__ = "tank"
    
    # Basic Info
    tank_number = Column(String(50), nullable=False, index=True)
    tank_name = Column(String(100), nullable=False)
    
    # Capacity
    capacity = Column(Numeric(15, 2), nullable=False)  # Total capacity in liters
    current_stock = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)  # Current stock in liters
    min_level = Column(Numeric(15, 2), default=Decimal("1000.00"), nullable=True)  # Minimum level alert
    is_active = Column(Integer, default=1, nullable=False)  # 1 = active, 0 = inactive
    
    @property
    def reorder_level(self):
        """Alias for min_level to match frontend expectations"""
        return self.min_level
    
    @property
    def unit_of_measure(self):
        """Default unit of measure"""
        return "Liters"
    
    # Product (link to Item/Product)
    product_id = Column(Integer, ForeignKey("item.id"), nullable=False)
    
    # Foreign Keys
    station_id = Column(Integer, ForeignKey("station.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    station = relationship("Station", back_populates="tanks")
    product = relationship("Item", back_populates="tanks")
    company = relationship("Company")
    nozzles = relationship("Nozzle", back_populates="tank")
    dip_readings = relationship("TankDip", back_populates="tank", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Tank(number={self.tank_number}, product={self.product_id}, stock={self.current_stock}L)>"




