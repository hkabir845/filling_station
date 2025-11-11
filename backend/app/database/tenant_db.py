"""
Tenant-Specific Database Connection Management
Creates database connections with tenant-specific schema search paths
"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from typing import Dict, Optional
from app.config import settings
import threading

# Cache for tenant-specific engines
_tenant_engines: Dict[str, any] = {}
_tenant_sessions: Dict[str, sessionmaker] = {}
_lock = threading.Lock()


def get_tenant_engine(subdomain: str):
    """
    Get or create database engine for specific tenant schema
    """
    if not subdomain:
        return None
    
    # Normalize subdomain
    subdomain = subdomain.lower()
    
    # Check cache
    if subdomain in _tenant_engines:
        return _tenant_engines[subdomain]
    
    with _lock:
        # Double-check after acquiring lock
        if subdomain in _tenant_engines:
            return _tenant_engines[subdomain]
        
        # Create engine with tenant-specific schema search path
        # For SQLite, we'll use a different approach (attach database or use separate files)
        # For PostgreSQL, we can use search_path
        
        database_url = settings.DATABASE_URL
        
        if database_url.startswith("sqlite"):
            # SQLite doesn't support schemas natively
            # We'll use a workaround: create separate database files per tenant
            # Or use a single database with table prefixes
            # For now, we'll use the same database but filter by company_id
            # This maintains backward compatibility
            engine = create_engine(
                database_url,
                pool_pre_ping=True,
                pool_size=10,
                max_overflow=20,
                echo=False,
                connect_args={"check_same_thread": False} if "sqlite" in database_url else {}
            )
        else:
            # PostgreSQL: Use search_path to set schema
            engine = create_engine(
                database_url,
                pool_pre_ping=True,
                pool_size=10,
                max_overflow=20,
                echo=False,
                connect_args={
                    "options": f"-csearch_path={subdomain},public"
                }
            )
        
        _tenant_engines[subdomain] = engine
        return engine


def get_tenant_db(subdomain: Optional[str] = None) -> Session:
    """
    Get database session for specific tenant
    If subdomain is None, returns default session
    """
    if not subdomain:
        from app.database import SessionLocal
        return SessionLocal()
    
    subdomain = subdomain.lower()
    
    # Get or create session factory for this tenant
    if subdomain not in _tenant_sessions:
        engine = get_tenant_engine(subdomain)
        if engine:
            _tenant_sessions[subdomain] = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=engine
            )
        else:
            # Fallback to default
            from app.database import SessionLocal
            return SessionLocal()
    
    return _tenant_sessions[subdomain]()


def create_tenant_schema(subdomain: str, db: Session) -> bool:
    """
    Create schema for tenant (PostgreSQL only)
    For SQLite, this is a no-op (we use company_id filtering)
    """
    database_url = settings.DATABASE_URL
    
    if not database_url.startswith("postgresql"):
        # SQLite doesn't support schemas
        # We'll continue using company_id filtering
        return True
    
    try:
        # Create schema if it doesn't exist
        db.execute(text(f"CREATE SCHEMA IF NOT EXISTS {subdomain}"))
        db.commit()
        return True
    except Exception as e:
        print(f"Error creating schema for {subdomain}: {e}")
        db.rollback()
        return False


def create_tenant_tables(subdomain: str, db: Session) -> bool:
    """
    Create all tables in tenant schema
    This copies the table structure from public schema to tenant schema
    """
    database_url = settings.DATABASE_URL
    
    if not database_url.startswith("postgresql"):
        # SQLite: Tables are shared, filtering by company_id
        return True
    
    try:
        from app.database import Base
        from sqlalchemy import MetaData
        
        # Get metadata for all models
        metadata = Base.metadata
        
        # Create tables in tenant schema
        # Note: This is a simplified approach
        # In production, you might want to use Alembic migrations per schema
        engine = get_tenant_engine(subdomain)
        if engine:
            for table in metadata.tables.values():
                # Create table in tenant schema
                table.schema = subdomain
                table.create(bind=engine, checkfirst=True)
        
        db.commit()
        return True
    except Exception as e:
        print(f"Error creating tables for {subdomain}: {e}")
        db.rollback()
        return False


def migrate_tenant_data(company_id: int, subdomain: str, db: Session) -> bool:
    """
    Migrate existing data from public schema to tenant schema
    This is used when converting from shared schema to separate schemas
    """
    database_url = settings.DATABASE_URL
    
    if not database_url.startswith("postgresql"):
        # SQLite: Data is already in shared tables, no migration needed
        return True
    
    try:
        # This would copy data from public schema to tenant schema
        # Implementation depends on your specific needs
        # For now, we'll leave this as a placeholder
        pass
        return True
    except Exception as e:
        print(f"Error migrating data for {subdomain}: {e}")
        return False

