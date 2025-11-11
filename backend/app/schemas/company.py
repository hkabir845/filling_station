"""
Company Schemas - Multi-Tenant Support
"""
from pydantic import BaseModel, Field, EmailStr, model_validator
from typing import Optional, Any
from datetime import datetime

class CompanyBase(BaseModel):
    """Base schema for company"""
    company_name: str = Field(alias="name")
    legal_name: Optional[str] = None
    tax_id: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    currency: str = Field(default="USD")
    fiscal_year_start: str = Field(default="01-01", description="MM-DD format")
    subdomain: Optional[str] = Field(None, description="Subdomain for multi-tenant routing (e.g., company1)")
    custom_domain: Optional[str] = Field(None, description="Custom domain for domain-based SaaS (e.g., company1.com)")
    domain_status: Optional[str] = Field(None, description="Domain status: pending, verified, active, failed")
    is_active: bool = Field(default=True)
    
    class Config:
        populate_by_name = True

class CompanyCreate(CompanyBase):
    """Schema for creating company"""
    pass

class CompanyUpdate(BaseModel):
    """Schema for updating company"""
    company_name: Optional[str] = None
    legal_name: Optional[str] = None
    tax_id: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    currency: Optional[str] = None
    fiscal_year_start: Optional[int] = None
    subdomain: Optional[str] = None
    custom_domain: Optional[str] = None
    is_active: Optional[bool] = None

class CompanyResponse(CompanyBase):
    """Schema for company response"""
    id: int
    created_at: datetime
    updated_at: datetime

    @model_validator(mode='before')
    @classmethod
    def map_name_to_company_name(cls, data: Any) -> Any:
        """Map model.name to schema.company_name"""
        if isinstance(data, dict):
            # If name exists, rename it to company_name
            if 'name' in data and 'company_name' not in data:
                data['company_name'] = data.pop('name')
        elif hasattr(data, '__dict__'):
            # If it's a model instance, convert to dict and map
            data_dict = data.__dict__.copy()
            if 'name' in data_dict and 'company_name' not in data_dict:
                data_dict['company_name'] = data_dict.pop('name')
            data = data_dict
        return data

    class Config:
        from_attributes = True
        populate_by_name = True










