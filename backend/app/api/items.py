"""
Items/Products API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional

from app.database import get_db
from app.models.user import User, UserRole
from app.models.item import Item, ItemType
from app.schemas.item import ItemCreate, ItemUpdate, ItemResponse
from app.utils.security import get_current_active_user, check_permission
from app.utils.auto_numbering import generate_item_number

router = APIRouter()


@router.get("/", response_model=List[ItemResponse])
async def get_items(
    skip: int = 0,
    limit: int = 100,
    pos_only: bool = False,
    pos_category: Optional[str] = None,
    item_types: Optional[List[ItemType]] = Query(default=None),
    search: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all items/products for the company"""
    # Handle case where user might not have company_id
    company_id = current_user.company_id or 1
    items_query = db.query(Item).filter(
        Item.company_id == company_id,
        Item.is_deleted == False
    )

    if pos_only:
        items_query = items_query.filter(Item.is_pos_available == True)

    if pos_category:
        items_query = items_query.filter(Item.pos_category == pos_category)

    if item_types:
        items_query = items_query.filter(Item.item_type.in_(item_types))

    if search:
        like_pattern = f"%{search}%"
        items_query = items_query.filter(
            or_(
                Item.name.ilike(like_pattern),
                Item.item_number.ilike(like_pattern),
                Item.category.ilike(like_pattern)
            )
        )

    items = items_query.offset(skip).limit(limit).all()
    
    return items


@router.get("/{item_id}", response_model=ItemResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
async def get_item(
    item_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific item/product"""
    item = db.query(Item).filter(
        Item.id == item_id,
        Item.company_id == current_user.company_id,
        Item.is_deleted == False
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    
    return item


@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def create_item(
    item_data: ItemCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new item/product"""
    item_number = generate_item_number(db, current_user.company_id)
    
    new_item = Item(
        item_number=item_number,
        name=item_data.name,
        description=item_data.description,
        item_type=item_data.item_type,
        unit_price=item_data.unit_price,
        cost=item_data.cost,
        quantity_on_hand=item_data.quantity_on_hand,
        unit=item_data.unit,
        category=item_data.category,
        pos_category=item_data.pos_category,
        barcode=item_data.barcode,
        is_taxable=item_data.is_taxable,
        is_pos_available=item_data.is_pos_available,
        company_id=current_user.company_id
    )
    
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    
    return new_item


@router.put("/{item_id}", response_model=ItemResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def update_item(
    item_id: int,
    item_data: ItemUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update an item/product"""
    item = db.query(Item).filter(
        Item.id == item_id,
        Item.company_id == current_user.company_id,
        Item.is_deleted == False
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    
    update_data = item_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)
    
    db.commit()
    db.refresh(item)
    
    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
async def delete_item(
    item_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete an item/product (soft delete)"""
    item = db.query(Item).filter(
        Item.id == item_id,
        Item.company_id == current_user.company_id
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    
    item.is_deleted = True
    item.is_active = False
    db.commit()
    
    return None




