"""
Tenant Database Utilities
Helper functions for getting tenant-specific database sessions
"""
from fastapi import Request, Depends
from sqlalchemy.orm import Session
from typing import Generator
# Import will be done in function to avoid circular imports
from app.database.tenant_db import get_tenant_db
from app.database import get_db as get_default_db


def get_tenant_subdomain_from_state(request: Request) -> str:
    """Get tenant subdomain from request state"""
    return getattr(request.state, "tenant_subdomain", None)


def get_db(request: Request) -> Generator[Session, None, None]:
    """
    Get database session - uses tenant-specific session if subdomain is present
    Falls back to default session if no subdomain
    """
    subdomain = get_tenant_subdomain_from_state(request)
    
    if subdomain:
        # Use tenant-specific database
        db = get_tenant_db(subdomain)
    else:
        # Use default database (for public/admin endpoints)
        db = next(get_default_db())
    
    try:
        yield db
    finally:
        db.close()


def get_tenant_db_dependency(request: Request) -> Generator[Session, None, None]:
    """
    Dependency that requires a tenant subdomain
    Raises 404 if no tenant subdomain is found
    """
    from fastapi import HTTPException
    
    subdomain = get_tenant_subdomain_from_state(request)
    
    if not subdomain:
        raise HTTPException(
            status_code=404,
            detail="Tenant subdomain not found. Please access via subdomain (e.g., company1.app.com)"
        )
    
    db = get_tenant_db(subdomain)
    try:
        yield db
    finally:
        db.close()

