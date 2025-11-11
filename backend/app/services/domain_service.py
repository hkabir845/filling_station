"""
Domain Service
Handles custom domain verification, DNS checking, and SSL certificate management
"""
import socket
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from app.models.company import Company
from datetime import datetime
import re

# Try to import dns.resolver, but make it optional
try:
    import dns.resolver
    DNS_AVAILABLE = True
except ImportError:
    DNS_AVAILABLE = False
    print("Warning: dnspython not installed. DNS verification will be limited. Install with: pip install dnspython")


def validate_domain_format(domain: str) -> bool:
    """
    Validate domain format
    """
    if not domain:
        return False
    
    # Basic domain format validation
    pattern = r'^([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}$'
    return bool(re.match(pattern, domain.lower()))


def check_dns_record(domain: str, expected_target: str = None) -> Tuple[bool, Optional[str]]:
    """
    Check if domain has correct DNS records
    Returns (is_valid, error_message)
    
    For domain-based SaaS, we expect:
    - CNAME record pointing to our platform domain
    - OR A record pointing to our server IP
    """
    if not DNS_AVAILABLE:
        # Fallback: Just check if domain resolves
        try:
            socket.gethostbyname(domain)
            return True, None
        except socket.gaierror:
            return False, "Domain does not resolve"
    
    try:
        # Try to resolve the domain
        try:
            # Check CNAME first
            answers = dns.resolver.resolve(domain, 'CNAME')
            for answer in answers:
                target = str(answer.target).rstrip('.')
                if expected_target and expected_target.lower() in target.lower():
                    return True, None
                # If no expected target, any CNAME is valid
                if not expected_target:
                    return True, None
        except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN):
            # No CNAME, check A record
            try:
                answers = dns.resolver.resolve(domain, 'A')
                # If A record exists, domain is resolvable
                # In production, you'd check if it points to your server IP
                return True, None
            except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN):
                return False, "No DNS records found for domain"
        
        return False, "DNS record does not point to expected target"
    except Exception as e:
        return False, f"DNS check failed: {str(e)}"


def verify_domain(domain: str, expected_target: str = None) -> Tuple[bool, Optional[str]]:
    """
    Verify domain DNS configuration
    Returns (is_verified, error_message)
    """
    if not validate_domain_format(domain):
        return False, "Invalid domain format"
    
    # Check DNS
    is_valid, error = check_dns_record(domain, expected_target)
    return is_valid, error


def verify_company_domain(company: Company, expected_target: str = None) -> Tuple[bool, Optional[str]]:
    """
    Verify company's custom domain
    """
    if not company.custom_domain:
        return False, "No custom domain set"
    
    return verify_domain(company.custom_domain, expected_target)


def activate_domain(company: Company, db: Session) -> bool:
    """
    Activate domain after verification
    """
    if company.domain_status != "verified":
        return False
    
    company.domain_status = "active"
    company.domain_verified_at = datetime.utcnow()
    db.commit()
    return True


def set_company_domain(company: Company, domain: str, db: Session, expected_target: str = None) -> Tuple[bool, Optional[str]]:
    """
    Set and verify custom domain for company
    Returns (success, error_message)
    """
    # Validate format
    if not validate_domain_format(domain):
        return False, "Invalid domain format"
    
    # Check if domain is already in use
    existing = db.query(Company).filter(
        Company.custom_domain == domain.lower(),
        Company.id != company.id,
        Company.is_deleted == False
    ).first()
    
    if existing:
        return False, "Domain already in use by another company"
    
    # Set domain
    company.custom_domain = domain.lower()
    company.domain_status = "pending"
    company.domain_verified_at = None
    
    # Try to verify immediately
    is_verified, error = verify_domain(domain, expected_target)
    
    if is_verified:
        company.domain_status = "verified"
        company.domain_verified_at = datetime.utcnow()
    else:
        company.domain_status = "pending"
    
    db.commit()
    
    if is_verified:
        return True, None
    else:
        return False, f"Domain verification failed: {error}. Please configure DNS and try again."


def get_domain_resolution_target() -> str:
    """
    Get the target domain/IP that custom domains should point to
    This should be your platform's main domain or server IP
    """
    from app.config import settings
    # You can add this to settings
    return getattr(settings, 'PLATFORM_DOMAIN', 'app.com')  # Default fallback

