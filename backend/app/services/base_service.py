"""
Base Service Class for CRUD Operations
Eliminates code duplication across services
"""
from sqlalchemy.orm import Session
from typing import Type, TypeVar, Generic, List, Optional, Dict, Any
from fastapi import HTTPException, status
from pydantic import BaseModel

from app.database import Base
from app.utils.helpers import (
    generate_document_number,
    get_entity_or_404,
    soft_delete_entity,
    paginate_query,
    filter_by_company
)

T = TypeVar('T', bound=Base)
CreateSchema = TypeVar('CreateSchema', bound=BaseModel)
UpdateSchema = TypeVar('UpdateSchema', bound=BaseModel)


class BaseService(Generic[T, CreateSchema, UpdateSchema]):
    """
    Base service class providing common CRUD operations
    
    Usage:
        class CustomerService(BaseService[Customer, CustomerCreate, CustomerUpdate]):
            def __init__(self):
                super().__init__(Customer, "CUST")
    """
    
    def __init__(
        self,
        model: Type[T],
        number_prefix: str = None,
        entity_name: str = None
    ):
        self.model = model
        self.number_prefix = number_prefix
        self.entity_name = entity_name or model.__name__
    
    def get_all(
        self,
        db: Session,
        company_id: int,
        skip: int = 0,
        limit: int = 100,
        include_deleted: bool = False
    ) -> List[T]:
        """Get all entities for a company"""
        query = db.query(self.model)
        query = filter_by_company(query, company_id, include_deleted)
        return paginate_query(query, skip, limit).all()
    
    def get_by_id(
        self,
        db: Session,
        entity_id: int,
        company_id: int
    ) -> T:
        """Get entity by ID"""
        return get_entity_or_404(
            db,
            self.model,
            entity_id,
            company_id,
            f"{self.entity_name} not found"
        )
    
    def create(
        self,
        db: Session,
        obj_in: CreateSchema,
        company_id: int,
        **kwargs
    ) -> T:
        """Create new entity"""
        # Generate document number if prefix is set
        obj_data = obj_in.dict()
        
        if self.number_prefix:
            number_field = f"{self.entity_name.lower()}_number"
            obj_data[number_field] = generate_document_number(
                db,
                self.model,
                company_id,
                self.number_prefix
            )
        
        obj_data['company_id'] = company_id
        obj_data.update(kwargs)
        
        db_obj = self.model(**obj_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        
        return db_obj
    
    def update(
        self,
        db: Session,
        entity_id: int,
        obj_in: UpdateSchema,
        company_id: int
    ) -> T:
        """Update entity"""
        db_obj = self.get_by_id(db, entity_id, company_id)
        
        update_data = obj_in.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        db.commit()
        db.refresh(db_obj)
        
        return db_obj
    
    def delete(
        self,
        db: Session,
        entity_id: int,
        company_id: int
    ) -> bool:
        """Soft delete entity"""
        return soft_delete_entity(db, self.model, entity_id, company_id)
    
    def count(
        self,
        db: Session,
        company_id: int,
        include_deleted: bool = False
    ) -> int:
        """Count entities"""
        query = db.query(self.model)
        query = filter_by_company(query, company_id, include_deleted)
        return query.count()

















