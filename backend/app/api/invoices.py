"""
Invoices API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from decimal import Decimal

from app.database import get_db
from app.models.user import User, UserRole
from app.models.invoice import Invoice, InvoiceLineItem, InvoiceStatus
from app.models.customer import Customer
from app.models.item import Item
from app.schemas.invoice import InvoiceCreate, InvoiceResponse
from app.utils.security import get_current_active_user, check_permission

router = APIRouter()


def generate_invoice_number(db: Session, company_id: int) -> str:
    """Generate unique invoice number"""
    count = db.query(Invoice).filter(Invoice.company_id == company_id).count()
    return f"INV-{count + 1:06d}"


@router.get("/", response_model=List[InvoiceResponse], dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
async def get_invoices(
    skip: int = 0,
    limit: int = 100,
    status_filter: InvoiceStatus = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all invoices for the company"""
    query = db.query(Invoice).filter(
        Invoice.company_id == current_user.company_id,
        Invoice.is_deleted == False
    )
    
    if status_filter:
        query = query.filter(Invoice.status == status_filter)
    
    invoices = query.order_by(Invoice.invoice_date.desc()).offset(skip).limit(limit).all()
    
    return invoices


@router.get("/{invoice_id}", response_model=InvoiceResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
async def get_invoice(
    invoice_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific invoice"""
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id,
        Invoice.company_id == current_user.company_id,
        Invoice.is_deleted == False
    ).first()
    
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    return invoice


@router.post("/", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
async def create_invoice(
    invoice_data: InvoiceCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new invoice"""
    # Verify customer exists
    customer = db.query(Customer).filter(
        Customer.id == invoice_data.customer_id,
        Customer.company_id == current_user.company_id
    ).first()
    
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    # Generate invoice number
    invoice_number = generate_invoice_number(db, current_user.company_id)
    
    # Calculate totals
    subtotal = Decimal("0.00")
    tax_amount = Decimal("0.00")
    
    for line in invoice_data.line_items:
        line_amount = line.quantity * line.unit_price
        subtotal += line_amount
        # TODO: Calculate tax based on tax rules
    
    total_amount = subtotal + tax_amount
    
    # Create invoice
    new_invoice = Invoice(
        invoice_number=invoice_number,
        customer_id=invoice_data.customer_id,
        invoice_date=invoice_data.invoice_date,
        due_date=invoice_data.due_date,
        subtotal=subtotal,
        tax_amount=tax_amount,
        total_amount=total_amount,
        balance_due=total_amount,
        status=InvoiceStatus.DRAFT,
        company_id=current_user.company_id
    )
    
    db.add(new_invoice)
    db.flush()
    
    # Create line items
    for idx, line_data in enumerate(invoice_data.line_items, 1):
        line_amount = line_data.quantity * line_data.unit_price
        
        line_item = InvoiceLineItem(
            invoice_id=new_invoice.id,
            line_number=idx,
            item_id=line_data.item_id,
            description=line_data.description,
            quantity=line_data.quantity,
            unit_price=line_data.unit_price,
            amount=line_amount,
            tax_amount=Decimal("0.00")
        )
        db.add(line_item)
    
    db.commit()
    db.refresh(new_invoice)
    
    return new_invoice


@router.put("/{invoice_id}/status", response_model=InvoiceResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def update_invoice_status(
    invoice_id: int,
    new_status: InvoiceStatus,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update invoice status"""
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id,
        Invoice.company_id == current_user.company_id,
        Invoice.is_deleted == False
    ).first()
    
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    invoice.status = new_status
    db.commit()
    db.refresh(invoice)
    
    return invoice


@router.delete("/{invoice_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def delete_invoice(
    invoice_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete an invoice (soft delete)"""
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id,
        Invoice.company_id == current_user.company_id
    ).first()
    
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    invoice.is_deleted = True
    invoice.status = InvoiceStatus.VOID
    db.commit()
    
    return None

















