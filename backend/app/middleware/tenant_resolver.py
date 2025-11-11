"""
Tenant Resolver Middleware
Extracts tenant subdomain from request and sets it in request state
"""
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.company import Company
import re


def extract_subdomain(host: str) -> str:
    """
    Extract subdomain from host header
    Examples:
        company1.localhost:3000 -> company1
        company1.app.com -> company1
        localhost:3000 -> None (main domain)
        app.com -> None (main domain)
    """
    if not host:
        return None
    
    # Remove port if present
    host = host.split(':')[0]
    
    # Split by dots
    parts = host.split('.')
    
    # If we have more than 2 parts, first part is subdomain
    # localhost is special case - if it's localhost, check for subdomain pattern
    if 'localhost' in host or '127.0.0.1' in host:
        # For localhost, check if first part looks like a subdomain
        if len(parts) > 1 and parts[0] not in ['localhost', '127', '0', '1']:
            return parts[0]
        return None
    
    # For production domains, subdomain is first part if more than 2 parts
    if len(parts) >= 3:
        return parts[0]
    
    return None


def get_tenant_from_request(request: Request) -> str:
    """
    Get tenant identifier from request
    Priority:
    1. X-Tenant-Subdomain header (for development/testing)
    2. Custom domain lookup
    3. Subdomain extraction
    """
    # Check header first (for development/testing)
    tenant_header = request.headers.get("X-Tenant-Subdomain")
    if tenant_header:
        return tenant_header
    
    # Get host
    host = request.headers.get("host", "")
    if not host:
        return None
    
    # Remove port
    hostname = host.split(':')[0]
    
    # First, check if it's a custom domain
    # This will be checked in the middleware after database lookup
    
    # Extract subdomain as fallback
    subdomain = extract_subdomain(host)
    
    return subdomain


def get_tenant_by_custom_domain(hostname: str, db: Session) -> Company:
    """
    Look up tenant by custom domain
    """
    if not hostname:
        return None
    
    # Remove port if present
    hostname = hostname.split(':')[0].lower()
    
    # Look up company by custom domain
    company = db.query(Company).filter(
        Company.custom_domain == hostname,
        Company.domain_status.in_(["verified", "active"]),
        Company.is_deleted == False
    ).first()
    
    return company


def validate_tenant_subdomain(subdomain: str, db: Session) -> Company:
    """
    Validate that subdomain exists and return company
    """
    if not subdomain:
        return None
    
    # Validate subdomain format (alphanumeric and hyphens only)
    if not re.match(r'^[a-z0-9]([a-z0-9-]*[a-z0-9])?$', subdomain.lower()):
        return None
    
    # Look up company by subdomain
    company = db.query(Company).filter(
        Company.subdomain == subdomain.lower(),
        Company.is_deleted == False
    ).first()
    
    return company


class TenantResolverMiddleware(BaseHTTPMiddleware):
    """
    Middleware to resolve tenant from subdomain and set in request state
    """
    
    async def dispatch(self, request: Request, call_next):
        # Handle OPTIONS requests (CORS preflight) - skip tenant resolution
        if request.method == "OPTIONS":
            return await call_next(request)
        
        # Skip tenant resolution for certain paths (auth, docs, health)
        skip_paths = [
            "/api/docs",
            "/api/redoc",
            "/api/openapi.json",
            "/api/auth",  # Skip tenant resolution for all auth endpoints
            "/health",
            "/"
        ]
        
        if any(request.url.path.startswith(path) for path in skip_paths):
            return await call_next(request)
        
        # Get hostname
        host = request.headers.get("host", "")
        hostname = host.split(':')[0].lower() if host else None
        
        db = SessionLocal()
        try:
            company = None
            subdomain = None
            
            # Priority 1: Check custom domain first
            if hostname:
                company = get_tenant_by_custom_domain(hostname, db)
                if company:
                    request.state.tenant_subdomain = company.subdomain
                    request.state.tenant_company = company
                    request.state.tenant_company_id = company.id
                    request.state.is_custom_domain = True
                else:
                    # Priority 2: Check subdomain
                    subdomain = get_tenant_from_request(request)
                    if subdomain:
                        company = validate_tenant_subdomain(subdomain, db)
                        if company:
                            request.state.tenant_subdomain = subdomain
                            request.state.tenant_company = company
                            request.state.tenant_company_id = company.id
                            request.state.is_custom_domain = False
                        else:
                            request.state.tenant_subdomain = subdomain
                            request.state.tenant_company = None
                            request.state.tenant_company_id = None
                            request.state.is_custom_domain = False
                    else:
                        request.state.tenant_subdomain = None
                        request.state.tenant_company = None
                        request.state.tenant_company_id = None
                        request.state.is_custom_domain = False
            else:
                request.state.tenant_subdomain = None
                request.state.tenant_company = None
                request.state.tenant_company_id = None
                request.state.is_custom_domain = False
        finally:
            db.close()
        
        response = await call_next(request)
        return response


def get_tenant_subdomain_from_state(request: Request) -> str:
    """Get tenant subdomain from request state"""
    return getattr(request.state, "tenant_subdomain", None)


def get_tenant_company_from_state(request: Request) -> Company:
    """Get tenant company from request state"""
    return getattr(request.state, "tenant_company", None)


def get_tenant_company_id_from_state(request: Request) -> int:
    """Get tenant company ID from request state"""
    return getattr(request.state, "tenant_company_id", None)

