"""
Item/Product Model (QuickBooks Style)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Enum as SQLEnum, Text, Boolean
from sqlalchemy.orm import relationship
from enum import Enum
from decimal import Decimal

from app.models.base import BaseModel


class ItemType(str, Enum):
    """Item types following QuickBooks/Modern POS model"""
    INVENTORY = "inventory"  # Tracked inventory (fuel, store goods)
    NON_INVENTORY = "non_inventory"  # Non-tracked products
    SERVICE = "service"  # Labor / service items
    DISCOUNT = "discount"  # Discount as a negative line
    OTHER_CHARGE = "other_charge"  # Fees / surcharges
    GROUP = "group"  # Bundle/group of items
    PAYMENT = "payment"  # Deposits / gift-card redemptions
    SUBTOTAL = "subtotal"  # Subtotal separator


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
    
    # Categorisation / POS grouping
    category = Column(String(100), nullable=True)
    pos_category = Column(String(50), default="general", nullable=False)  # fuel, general, service, etc.
    barcode = Column(String(100), nullable=True)
    
    # Pricing
    unit_price = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    cost = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Inventory (only for INVENTORY type)
    quantity_on_hand = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    reorder_point = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=True)
    
    # Unit of Measure
    unit = Column(String(20), default="each", nullable=False)  # each, liter, gallon, kg, etc.
    
    # Tax & visibility
    is_taxable = Column(Boolean, default=True, nullable=False)
    is_pos_available = Column(Boolean, default=True, nullable=False)
    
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

















