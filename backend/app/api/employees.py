"""
Employee Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.employee import Employee
from app.models.user import User, UserRole
from app.schemas.employee import EmployeeCreate, EmployeeUpdate, EmployeeResponse
from app.utils.security import check_permission, get_current_active_user
from datetime import date

router = APIRouter()

@router.get("/", response_model=List[EmployeeResponse])
def get_employees(
    skip: int = 0, 
    limit: int = 100,
    search: str = None,
    role: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all employees for the current user's company"""
    try:
        # Get company_id from current user
        company_id = current_user.company_id or 1
        print(f"[Employees API] Fetching employees for company_id={company_id}, user={current_user.username}")
    except Exception as e:
        print(f"[Employees API] Error getting current user: {e}")
        raise HTTPException(status_code=401, detail="Authentication required")
    
    # Get all employees from employee table for this company
    employees = db.query(Employee).filter(
        Employee.company_id == company_id,
        Employee.is_deleted == False
    ).offset(skip).limit(limit).all()
    
    # Get all users who don't have employee records and create employee records for them
    # Only for the current company
    users_without_employees = db.query(User).filter(
        User.employee_id.is_(None),
        User.company_id == company_id,
        User.is_deleted == False
    ).all()
    
    # Create employee records for users who don't have one
    for user in users_without_employees:
        try:
            # Parse full_name to first_name and last_name
            full_name = user.full_name or user.username or f"User{user.id}"
            name_parts = full_name.split(' ', 1) if full_name else ['User', '']
            first_name = name_parts[0] if len(name_parts) > 0 else 'User'
            last_name = name_parts[1] if len(name_parts) > 1 else ''
            
            # Generate employee number from username or user ID
            employee_number = f"EMP{user.id:04d}"
            
            # Check if employee number already exists for this company
            existing = db.query(Employee).filter(
                Employee.employee_number == employee_number,
                Employee.company_id == company_id,
                Employee.is_deleted == False
            ).first()
            if existing:
                # Link user to existing employee
                user.employee_id = existing.id
                db.commit()
                continue
            
            # Create employee record from user
            new_employee = Employee(
                employee_number=employee_number,
                first_name=first_name,
                last_name=last_name,
                display_name=full_name,
                email=user.email,
                phone=None,
                hire_date=date.today(),
                job_title=user.role.value.title() if user.role else None,
                department=None,
                company_id=company_id,
                is_active=True,
                is_deleted=False
            )
            db.add(new_employee)
            db.flush()  # Get the ID without committing
            
            # Link user to the new employee
            user.employee_id = new_employee.id
        except Exception as e:
            # Log error but continue processing other users
            print(f"Error creating employee for user {user.id}: {e}")
            continue
    
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Error committing employee records: {e}")
    
    # Query again to get all employees including newly created ones
    try:
        query = db.query(Employee).filter(
            Employee.company_id == company_id,
            Employee.is_deleted == False
        )
        
        # Apply search filter if provided
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                (Employee.display_name.ilike(search_term)) |
                (Employee.first_name.ilike(search_term)) |
                (Employee.last_name.ilike(search_term)) |
                (Employee.employee_number.ilike(search_term)) |
                (Employee.email.ilike(search_term))
            )
        
        # Apply role/job_title filter if provided
        if role:
            query = query.filter(Employee.job_title.ilike(f"%{role}%"))
        
        all_employees = query.offset(skip).limit(limit).all()
        
        # Validate each employee can be serialized
        validated_employees = []
        for emp in all_employees:
            try:
                # FastAPI will handle the serialization using response_model
                # But we can pre-validate to catch any schema issues
                validated_employees.append(emp)
            except Exception as e:
                print(f"Error validating employee {emp.id}: {e}")
                continue
        
        print(f"[Employees API] Returning {len(validated_employees)} employees")
        return validated_employees
    except HTTPException:
        raise
    except Exception as e:
        print(f"[Employees API] Error fetching employees: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error fetching employees: {str(e)}")

@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(
    employee_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific employee"""
    company_id = current_user.company_id or 1
    employee = db.query(Employee).filter(
        Employee.id == employee_id,
        Employee.company_id == company_id,
        Employee.is_deleted == False
    ).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee

@router.post("/", response_model=EmployeeResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def create_employee(
    employee: EmployeeCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new employee"""
    company_id = current_user.company_id or 1
    
    employee_data = employee.dict()
    # Map employee_code to employee_number for the model
    if 'employee_code' in employee_data:
        employee_data['employee_number'] = employee_data.pop('employee_code')
    
    # Check if employee number already exists for this company
    employee_number = employee_data.get('employee_number')
    if employee_number:
        existing = db.query(Employee).filter(
            Employee.employee_number == employee_number,
            Employee.company_id == company_id,
            Employee.is_deleted == False
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail=f"Employee with code {employee_number} already exists")
    
    # Generate display_name from first_name and last_name
    first_name = employee_data.get('first_name', '')
    last_name = employee_data.get('last_name', '')
    employee_data['display_name'] = f"{first_name} {last_name}".strip()
    employee_data['company_id'] = company_id
    employee_data['is_deleted'] = False
    # Ensure is_active is set (default is True from schema)
    if 'is_active' not in employee_data:
        employee_data['is_active'] = True
    
    db_employee = Employee(**employee_data)
    db.add(db_employee)
    db.commit()
    db.refresh(db_employee)
    return db_employee

@router.put("/{employee_id}", response_model=EmployeeResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def update_employee(
    employee_id: int, 
    employee: EmployeeUpdate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update an employee"""
    company_id = current_user.company_id or 1
    db_employee = db.query(Employee).filter(
        Employee.id == employee_id,
        Employee.company_id == company_id,
        Employee.is_deleted == False
    ).first()
    if not db_employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    update_data = employee.dict(exclude_unset=True)
    
    # Update display_name if first_name or last_name changed
    if 'first_name' in update_data or 'last_name' in update_data:
        first_name = update_data.get('first_name', db_employee.first_name)
        last_name = update_data.get('last_name', db_employee.last_name)
        update_data['display_name'] = f"{first_name} {last_name}".strip()
    
    for key, value in update_data.items():
        setattr(db_employee, key, value)
    
    db.commit()
    db.refresh(db_employee)
    return db_employee

@router.delete("/{employee_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_employee(
    employee_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete an employee (soft delete)"""
    company_id = current_user.company_id or 1
    db_employee = db.query(Employee).filter(
        Employee.id == employee_id,
        Employee.company_id == company_id,
        Employee.is_deleted == False
    ).first()
    if not db_employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    # Soft delete - set is_deleted to True
    db_employee.is_deleted = True
    db.commit()
    return {"message": "Employee deleted"}










