"""
Bill (Purchase) Management API
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from decimal import Decimal

from app.database import get_db
from app.models.bill import Bill, BillLineItem, BillStatus
from app.models.user import User, UserRole
from app.models.vendor import Vendor
from app.schemas.bill import BillCreate, BillUpdate, BillResponse, BillLineCreate
from app.utils.security import check_permission, get_current_active_user
from app.utils.auto_numbering import generate_bill_number

router = APIRouter()


@router.get("/", response_model=List[BillResponse], dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def get_bills(
    skip: int = 0,
    limit: int = 100,
    status_filter: Optional[str] = None,
    vendor_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all bills for the company"""
    query = db.query(Bill).filter(
        Bill.company_id == current_user.company_id,
        Bill.is_deleted == False
    )
    
    if status_filter:
        query = query.filter(Bill.status == status_filter)
    
    if vendor_id:
        query = query.filter(Bill.vendor_id == vendor_id)
    
    bills = query.order_by(Bill.bill_date.desc()).offset(skip).limit(limit).all()
    
    # Build response with vendor info
    result = []
    for bill in bills:
        vendor = db.query(Vendor).filter(Vendor.id == bill.vendor_id).first()
        bill_dict = {
            "id": bill.id,
            "bill_number": bill.bill_number,
            "vendor_id": bill.vendor_id,
            "vendor_name": vendor.display_name if vendor else None,
            "vendor_number": vendor.vendor_number if vendor else None,
            "bill_date": bill.bill_date,
            "due_date": bill.due_date,
            "vendor_reference": bill.vendor_reference,
            "memo": bill.memo,
            "status": bill.status.value if hasattr(bill.status, 'value') else str(bill.status),
            "subtotal": bill.subtotal,
            "tax_amount": bill.tax_amount,
            "total_amount": bill.total_amount,
            "amount_paid": bill.amount_paid,
            "balance_due": bill.balance_due,
            "created_at": bill.created_at,
            "updated_at": bill.updated_at,
            "lines": [
                {
                    "id": line.id,
                    "bill_id": line.bill_id,
                    "line_number": line.line_number,
                    "description": line.description,
                    "item_id": line.item_id,
                    "expense_account_id": line.expense_account_id,
                    "quantity": line.quantity,
                    "unit_cost": line.unit_cost,
                    "amount": line.amount,
                    "tax_amount": line.tax_amount
                }
                for line in bill.line_items
            ]
        }
        result.append(bill_dict)
    
    return result


@router.get("/{bill_id}", response_model=BillResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def get_bill(
    bill_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific bill"""
    bill = db.query(Bill).filter(
        Bill.id == bill_id,
        Bill.company_id == current_user.company_id,
        Bill.is_deleted == False
    ).first()
    
    if not bill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bill not found"
        )
    
    vendor = db.query(Vendor).filter(Vendor.id == bill.vendor_id).first()
    return {
        "id": bill.id,
        "bill_number": bill.bill_number,
        "vendor_id": bill.vendor_id,
        "vendor_name": vendor.display_name if vendor else None,
        "vendor_number": vendor.vendor_number if vendor else None,
        "bill_date": bill.bill_date,
        "due_date": bill.due_date,
        "vendor_reference": bill.vendor_reference,
        "memo": bill.memo,
        "status": bill.status.value if hasattr(bill.status, 'value') else str(bill.status),
        "subtotal": bill.subtotal,
        "tax_amount": bill.tax_amount,
        "total_amount": bill.total_amount,
        "amount_paid": bill.amount_paid,
        "balance_due": bill.balance_due,
        "created_at": bill.created_at,
        "updated_at": bill.updated_at,
        "lines": [
            {
                "id": line.id,
                "bill_id": line.bill_id,
                "line_number": line.line_number,
                "description": line.description,
                "item_id": line.item_id,
                "expense_account_id": line.expense_account_id,
                "quantity": line.quantity,
                "unit_cost": line.unit_cost,
                "amount": line.amount,
                "tax_amount": line.tax_amount
            }
            for line in bill.line_items
        ]
    }


@router.post("/", response_model=BillResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def create_bill(
    bill_data: BillCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new bill"""
    # Generate bill number
    bill_number = generate_bill_number(db, current_user.company_id)
    
    # Calculate totals from line items
    subtotal = Decimal("0.00")
    tax_amount = Decimal("0.00")
    
    for line in bill_data.lines:
        line_amount = line.quantity * line.unit_cost
        subtotal += line_amount
        tax_amount += line.tax_amount or Decimal("0.00")
    
    total_amount = subtotal + tax_amount
    
    # Create bill
    new_bill = Bill(
        bill_number=bill_number,
        vendor_id=bill_data.vendor_id,
        vendor_reference=bill_data.vendor_reference,
        bill_date=bill_data.bill_date,
        due_date=bill_data.due_date,
        memo=bill_data.memo,
        subtotal=subtotal,
        tax_amount=tax_amount,
        total_amount=total_amount,
        balance_due=total_amount,
        amount_paid=Decimal("0.00"),
        status=BillStatus.OPEN,
        company_id=current_user.company_id
    )
    
    db.add(new_bill)
    db.flush()
    
    # Add line items
    for idx, line_data in enumerate(bill_data.lines, start=1):
        line_item = BillLineItem(
            bill_id=new_bill.id,
            line_number=idx,
            description=line_data.description,
            item_id=line_data.item_id,
            expense_account_id=line_data.expense_account_id,
            quantity=line_data.quantity,
            unit_cost=line_data.unit_cost,
            amount=line_data.quantity * line_data.unit_cost,
            tax_amount=line_data.tax_amount or Decimal("0.00")
        )
        db.add(line_item)
    
    # Update vendor balance (if vendor exists)
    vendor = db.query(Vendor).filter(
        Vendor.id == bill_data.vendor_id,
        Vendor.company_id == current_user.company_id
    ).first()
    if vendor:
        vendor.current_balance = (vendor.current_balance or Decimal("0.00")) + total_amount
    
    db.commit()
    db.refresh(new_bill)
    
    # Build response
    vendor = db.query(Vendor).filter(Vendor.id == new_bill.vendor_id).first()
    return {
        "id": new_bill.id,
        "bill_number": new_bill.bill_number,
        "vendor_id": new_bill.vendor_id,
        "vendor_name": vendor.display_name if vendor else None,
        "vendor_number": vendor.vendor_number if vendor else None,
        "bill_date": new_bill.bill_date,
        "due_date": new_bill.due_date,
        "vendor_reference": new_bill.vendor_reference,
        "memo": new_bill.memo,
        "status": new_bill.status.value if hasattr(new_bill.status, 'value') else str(new_bill.status),
        "subtotal": new_bill.subtotal,
        "tax_amount": new_bill.tax_amount,
        "total_amount": new_bill.total_amount,
        "amount_paid": new_bill.amount_paid,
        "balance_due": new_bill.balance_due,
        "created_at": new_bill.created_at,
        "updated_at": new_bill.updated_at,
        "lines": [
            {
                "id": line.id,
                "bill_id": line.bill_id,
                "line_number": line.line_number,
                "description": line.description,
                "item_id": line.item_id,
                "expense_account_id": line.expense_account_id,
                "quantity": line.quantity,
                "unit_cost": line.unit_cost,
                "amount": line.amount,
                "tax_amount": line.tax_amount
            }
            for line in new_bill.line_items
        ]
    }


@router.put("/{bill_id}", response_model=BillResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def update_bill(
    bill_id: int,
    bill_data: BillUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a bill"""
    bill = db.query(Bill).filter(
        Bill.id == bill_id,
        Bill.company_id == current_user.company_id,
        Bill.is_deleted == False
    ).first()
    
    if not bill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bill not found"
        )
    
    # Update bill fields
    update_data = bill_data.dict(exclude_unset=True, exclude={'lines'})
    if 'status' in update_data:
        update_data['status'] = BillStatus[update_data['status'].upper()]
    
    for field, value in update_data.items():
        setattr(bill, field, value)
    
    # Update line items if provided
    if bill_data.lines is not None:
        # Delete existing line items
        db.query(BillLineItem).filter(BillLineItem.bill_id == bill.id).delete()
        
        # Recalculate totals
        subtotal = Decimal("0.00")
        tax_amount = Decimal("0.00")
        
        for idx, line_data in enumerate(bill_data.lines, start=1):
            line_item = BillLineItem(
                bill_id=bill.id,
                line_number=idx,
                description=line_data.description,
                item_id=line_data.item_id,
                expense_account_id=line_data.expense_account_id,
                quantity=line_data.quantity,
                unit_cost=line_data.unit_cost,
                amount=line_data.quantity * line_data.unit_cost,
                tax_amount=line_data.tax_amount or Decimal("0.00")
            )
            db.add(line_item)
            
            line_amount = line_data.quantity * line_data.unit_cost
            subtotal += line_amount
            tax_amount += line_data.tax_amount or Decimal("0.00")
        
        total_amount = subtotal + tax_amount
        bill.subtotal = subtotal
        bill.tax_amount = tax_amount
        bill.total_amount = total_amount
        bill.balance_due = total_amount - bill.amount_paid
    
    db.commit()
    db.refresh(bill)
    
    # Build response
    vendor = db.query(Vendor).filter(Vendor.id == bill.vendor_id).first()
    return {
        "id": bill.id,
        "bill_number": bill.bill_number,
        "vendor_id": bill.vendor_id,
        "vendor_name": vendor.display_name if vendor else None,
        "vendor_number": vendor.vendor_number if vendor else None,
        "bill_date": bill.bill_date,
        "due_date": bill.due_date,
        "vendor_reference": bill.vendor_reference,
        "memo": bill.memo,
        "status": bill.status.value if hasattr(bill.status, 'value') else str(bill.status),
        "subtotal": bill.subtotal,
        "tax_amount": bill.tax_amount,
        "total_amount": bill.total_amount,
        "amount_paid": bill.amount_paid,
        "balance_due": bill.balance_due,
        "created_at": bill.created_at,
        "updated_at": bill.updated_at,
        "lines": [
            {
                "id": line.id,
                "bill_id": line.bill_id,
                "line_number": line.line_number,
                "description": line.description,
                "item_id": line.item_id,
                "expense_account_id": line.expense_account_id,
                "quantity": line.quantity,
                "unit_cost": line.unit_cost,
                "amount": line.amount,
                "tax_amount": line.tax_amount
            }
            for line in bill.line_items
        ]
    }


@router.delete("/{bill_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
async def delete_bill(
    bill_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a bill (soft delete)"""
    bill = db.query(Bill).filter(
        Bill.id == bill_id,
        Bill.company_id == current_user.company_id
    ).first()
    
    if not bill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bill not found"
        )
    
    # Soft delete
    bill.is_deleted = True
    bill.status = BillStatus.VOID
    
    # Reverse vendor balance (if vendor exists and belongs to company)
    vendor = db.query(Vendor).filter(
        Vendor.id == bill.vendor_id,
        Vendor.company_id == current_user.company_id
    ).first()
    if vendor:
        new_balance = (vendor.current_balance or Decimal("0.00")) - bill.total_amount
        vendor.current_balance = max(Decimal("0.00"), new_balance)  # Don't go negative
    
    db.commit()
    
    return None
