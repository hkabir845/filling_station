"""
Item/Product Model (QuickBooks Style)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Enum as SQLEnum, Text, Boolean
from sqlalchemy.orm import relationship
from enum import Enum
from decimal import Decimal

from app.models.base import BaseModel


class ItemType(str, Enum):
    """Item types following QuickBooks model"""
    INVENTORY = "inventory"  # Tracked inventory
    NON_INVENTORY = "non_inventory"  # Non-tracked products
    SERVICE = "service"  # Services


class Item(BaseModel):
    """
    Item/Product model for inventory and services
    """
    __tablename__ = "item"
    
    # Basic Info
    item_number = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    item_type = Column(SQLEnum(ItemType), nullable=False)
    
    # Category
    category = Column(String(100), nullable=True)
    
    # Pricing
    unit_price = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    cost = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Inventory (only for INVENTORY type)
    quantity_on_hand = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    reorder_point = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=True)
    
    # Unit of Measure
    unit = Column(String(20), default="each", nullable=False)  # each, liter, gallon, kg, etc.
    
    # Tax
    is_taxable = Column(Boolean, default=True, nullable=False)
    
    # Chart of Accounts Integration
    income_account_id = Column(Integer, ForeignKey("chart_of_accounts.id"), nullable=True)
    expense_account_id = Column(Integer, ForeignKey("chart_of_accounts.id"), nullable=True)
    asset_account_id = Column(Integer, ForeignKey("chart_of_accounts.id"), nullable=True)
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company")
    income_account = relationship("ChartOfAccount", foreign_keys=[income_account_id])
    expense_account = relationship("ChartOfAccount", foreign_keys=[expense_account_id])
    asset_account = relationship("ChartOfAccount", foreign_keys=[asset_account_id])
    
    # Tanks (for filling station products)
    tanks = relationship("Tank", back_populates="product")
    
    def __repr__(self):
        return f"<Item(number={self.item_number}, name={self.name}, type={self.item_type})>"






