"""
Tenant Service
Handles tenant creation, schema setup, and management
"""
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.models.company import Company
from app.database.tenant_db import create_tenant_schema, create_tenant_tables
from app.database import Base
import re


def generate_subdomain(company_name: str, db: Session) -> str:
    """
    Generate a unique subdomain from company name
    """
    # Convert to lowercase and remove special characters
    subdomain = company_name.lower()
    subdomain = re.sub(r'[^a-z0-9-]', '', subdomain)
    subdomain = re.sub(r'-+', '-', subdomain)  # Replace multiple hyphens with single
    subdomain = subdomain.strip('-')  # Remove leading/trailing hyphens
    
    # Ensure it's not empty
    if not subdomain:
        subdomain = "company"
    
    # Make it unique
    base_subdomain = subdomain
    counter = 1
    while True:
        existing = db.query(Company).filter(
            Company.subdomain == subdomain
        ).first()
        
        if not existing:
            break
        
        subdomain = f"{base_subdomain}{counter}"
        counter += 1
    
    return subdomain


def validate_subdomain(subdomain: str) -> bool:
    """
    Validate subdomain format
    - Must be lowercase alphanumeric and hyphens
    - Must start and end with alphanumeric
    - Must be 3-63 characters
    """
    if not subdomain:
        return False
    
    if len(subdomain) < 3 or len(subdomain) > 63:
        return False
    
    # Must match pattern: lowercase alphanumeric and hyphens, start/end with alphanumeric
    pattern = r'^[a-z0-9]([a-z0-9-]*[a-z0-9])?$'
    return bool(re.match(pattern, subdomain))


def setup_tenant_schema(company: Company, db: Session) -> bool:
    """
    Setup database schema for new tenant
    Returns True if successful, False otherwise
    """
    if not company.subdomain:
        return False
    
    # Create schema (PostgreSQL only)
    if not create_tenant_schema(company.subdomain, db):
        return False
    
    # Create tables in schema (PostgreSQL only)
    if not create_tenant_tables(company.subdomain, db):
        return False
    
    return True


def create_tenant(company_data: dict, db: Session) -> Company:
    """
    Create a new tenant (company) with subdomain and schema setup
    """
    # Generate subdomain if not provided
    if 'subdomain' not in company_data or not company_data['subdomain']:
        company_data['subdomain'] = generate_subdomain(company_data['name'], db)
    else:
        # Validate provided subdomain
        if not validate_subdomain(company_data['subdomain']):
            raise ValueError(f"Invalid subdomain format: {company_data['subdomain']}")
        
        # Check if subdomain already exists
        existing = db.query(Company).filter(
            Company.subdomain == company_data['subdomain']
        ).first()
        
        if existing:
            raise ValueError(f"Subdomain already exists: {company_data['subdomain']}")
    
    # Create company
    company = Company(**company_data)
    db.add(company)
    db.flush()  # Flush to get company ID
    
    # Setup schema (PostgreSQL only, SQLite uses company_id filtering)
    # For SQLite, we'll skip schema creation
    from app.config import settings
    database_url = settings.DATABASE_URL
    if 'postgresql' in database_url:
        if not setup_tenant_schema(company, db):
            db.rollback()
            raise Exception("Failed to setup tenant schema")
    
    db.commit()
    db.refresh(company)
    
    return company

