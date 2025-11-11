"""
Company Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.company import Company
from app.models.user import User, UserRole
from app.schemas.company import CompanyCreate, CompanyUpdate, CompanyResponse
from app.utils.security import check_permission, get_current_active_user

router = APIRouter()

@router.get("/", response_model=List[CompanyResponse])
def get_companies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    companies = db.query(Company).offset(skip).limit(limit).all()
    return companies

@router.get("/current", response_model=CompanyResponse, dependencies=[Depends(get_current_active_user)])
def get_current_company(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get current user's company"""
    try:
        # Get company_id from user, handling None case
        user_company_id = getattr(current_user, 'company_id', None)
        
        # If user has no company_id, try to get default company (ID=1) or first company
        if not user_company_id:
            company = db.query(Company).filter(Company.id == 1).first()
            if not company:
                company = db.query(Company).first()
            if not company:
                raise HTTPException(status_code=404, detail="No company found. Please create a company first.")
            return company
        
        # Try to get user's company
        company = db.query(Company).filter(Company.id == user_company_id).first()
        if not company:
            # Fallback to default company if user's company doesn't exist
            company = db.query(Company).filter(Company.id == 1).first()
            if not company:
                company = db.query(Company).first()
            if not company:
                raise HTTPException(status_code=404, detail="Company not found")
        return company
    except HTTPException:
        raise
    except Exception as e:
        # Log the error with full traceback for debugging
        import traceback
        error_msg = f"Error in get_current_company: {type(e).__name__}: {str(e)}"
        print(error_msg)
        print(traceback.format_exc())
        # Return a more detailed error in development, generic in production
        import sys
        if hasattr(sys, 'gettrace') and sys.gettrace() is not None:  # Check if in debug mode
            raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
        else:
            raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{company_id}", response_model=CompanyResponse)
def get_company(company_id: int, db: Session = Depends(get_db)):
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company

@router.post("/", response_model=CompanyResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def create_company(company: CompanyCreate, db: Session = Depends(get_db)):
    """Create a new company with subdomain and tenant schema setup"""
    from app.services.tenant_service import create_tenant
    
    company_data = company.dict(by_alias=True)
    # The schema uses company_name with alias="name", so by_alias=True will give us "name"
    
    try:
        # Use tenant service to create company with subdomain and schema
        db_company = create_tenant(company_data, db)
        return db_company
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create company: {str(e)}")

@router.put("/{company_id}", response_model=CompanyResponse, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def update_company(company_id: int, company: CompanyUpdate, db: Session = Depends(get_db)):
    db_company = db.query(Company).filter(Company.id == company_id).first()
    if not db_company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    update_data = company.dict(exclude_unset=True, by_alias=True)
    # Map company_name to name for the model
    if 'company_name' in update_data:
        update_data['name'] = update_data.pop('company_name')
    
    for key, value in update_data.items():
        setattr(db_company, key, value)
    
    db.commit()
    db.refresh(db_company)
    return db_company

@router.delete("/{company_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_company(company_id: int, db: Session = Depends(get_db)):
    db_company = db.query(Company).filter(Company.id == company_id).first()
    if not db_company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    db.delete(db_company)
    db.commit()
    return {"message": "Company deleted"}





