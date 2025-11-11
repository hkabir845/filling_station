"""
Reusable Helper Functions
"""
from sqlalchemy.orm import Session
from typing import Type, TypeVar
from app.database import Base

T = TypeVar('T', bound=Base)


def generate_document_number(
    db: Session,
    model: Type[T],
    company_id: int,
    prefix: str,
    padding: int = 6
) -> str:
    """
    Generic function to generate unique document numbers
    
    Args:
        db: Database session
        model: SQLAlchemy model class
        company_id: Company ID for multi-tenant filtering
        prefix: Prefix for the number (e.g., "CUST", "INV", "SALE")
        padding: Number of digits for zero-padding (default: 6)
    
    Returns:
        Formatted document number (e.g., "CUST-000001")
    
    Usage:
        customer_number = generate_document_number(db, Customer, company_id, "CUST")
        invoice_number = generate_document_number(db, Invoice, company_id, "INV")
    """
    count = db.query(model).filter(model.company_id == company_id).count()
    return f"{prefix}-{count + 1:0{padding}d}"


def get_entity_or_404(
    db: Session,
    model: Type[T],
    entity_id: int,
    company_id: int,
    error_message: str = "Entity not found"
) -> T:
    """
    Generic function to get entity by ID or raise 404
    
    Args:
        db: Database session
        model: SQLAlchemy model class
        entity_id: ID of the entity
        company_id: Company ID for multi-tenant filtering
        error_message: Custom error message
    
    Returns:
        Entity instance
    
    Raises:
        HTTPException: If entity not found
    
    Usage:
        customer = get_entity_or_404(db, Customer, customer_id, company_id, "Customer not found")
    """
    from fastapi import HTTPException, status
    
    entity = db.query(model).filter(
        model.id == entity_id,
        model.company_id == company_id,
        model.is_deleted == False
    ).first()
    
    if not entity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error_message
        )
    
    return entity


def soft_delete_entity(
    db: Session,
    model: Type[T],
    entity_id: int,
    company_id: int
) -> bool:
    """
    Generic soft delete function
    
    Args:
        db: Database session
        model: SQLAlchemy model class
        entity_id: ID of the entity
        company_id: Company ID for multi-tenant filtering
    
    Returns:
        True if deleted successfully
    
    Raises:
        HTTPException: If entity not found
    
    Usage:
        soft_delete_entity(db, Customer, customer_id, company_id)
    """
    entity = get_entity_or_404(db, model, entity_id, company_id)
    entity.is_deleted = True
    entity.is_active = False
    db.commit()
    return True


def paginate_query(query, skip: int = 0, limit: int = 100):
    """
    Generic pagination function
    
    Args:
        query: SQLAlchemy query object
        skip: Number of records to skip
        limit: Maximum number of records to return
    
    Returns:
        Paginated query
    
    Usage:
        query = db.query(Customer).filter(...)
        results = paginate_query(query, skip=0, limit=50).all()
    """
    return query.offset(skip).limit(limit)


def filter_by_company(query, company_id: int, include_deleted: bool = False):
    """
    Generic filter for company and deleted status
    
    Args:
        query: SQLAlchemy query object
        company_id: Company ID
        include_deleted: Whether to include deleted records
    
    Returns:
        Filtered query
    
    Usage:
        query = db.query(Customer)
        query = filter_by_company(query, company_id)
        results = query.all()
    """
    query = query.filter_by(company_id=company_id)
    if not include_deleted:
        query = query.filter_by(is_deleted=False)
    return query

















