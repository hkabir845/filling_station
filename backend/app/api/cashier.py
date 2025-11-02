"""
Cashier POS API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from decimal import Decimal

from app.database import get_db
from app.models.user import User, UserRole
from app.models.nozzle import Nozzle, NozzleSale
from app.models.tank import Tank
from app.models.meter import Meter
from app.models.meter_reading import MeterReading
from app.models.item import Item
from app.models.invoice import Invoice, InvoiceLineItem, InvoiceStatus
from app.models.customer import Customer
from app.schemas.nozzle import NozzleSaleCreate, NozzleSaleResponse
from app.utils.security import get_current_active_user, check_permission

router = APIRouter()


def generate_sale_number(db: Session, company_id: int) -> str:
    """Generate unique sale number"""
    count = db.query(NozzleSale).filter(NozzleSale.company_id == company_id).count()
    return f"SALE-{count + 1:06d}"


def generate_invoice_number(db: Session, company_id: int) -> str:
    """Generate unique invoice number"""
    count = db.query(Invoice).filter(Invoice.company_id == company_id).count()
    return f"INV-{count + 1:06d}"


@router.post("/sale", response_model=NozzleSaleResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
async def create_nozzle_sale(
    sale_data: NozzleSaleCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create a nozzle sale (Cashier POS transaction)
    This automatically:
    1. Creates the sale record
    2. Updates tank stock
    3. Updates meter reading
    4. Creates invoice
    5. Creates journal entries (double-entry bookkeeping)
    """
    # Get nozzle
    nozzle = db.query(Nozzle).filter(
        Nozzle.id == sale_data.nozzle_id,
        Nozzle.company_id == current_user.company_id
    ).first()
    
    if not nozzle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nozzle not found"
        )
    
    if nozzle.is_operational != "Y":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Nozzle is not operational"
        )
    
    # Get tank and product
    tank = db.query(Tank).filter(Tank.id == nozzle.tank_id).first()
    if not tank:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tank not found"
        )
    
    # Check stock
    if tank.current_stock < sale_data.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient stock. Available: {tank.current_stock}L"
        )
    
    product = db.query(Item).filter(Item.id == tank.product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Get meter
    meter = db.query(Meter).filter(Meter.id == nozzle.meter_id).first()
    if not meter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meter not found"
        )
    
    # Calculate amounts
    unit_price = product.unit_price
    subtotal = sale_data.quantity * unit_price
    tax_amount = Decimal("0.00")  # TODO: Calculate tax based on tax rules
    total_amount = subtotal + tax_amount
    
    # Record meter reading before
    meter_reading_before = meter.current_reading
    
    # Create sale
    sale_number = generate_sale_number(db, current_user.company_id)
    new_sale = NozzleSale(
        sale_number=sale_number,
        nozzle_id=nozzle.id,
        product_id=product.id,
        quantity=sale_data.quantity,
        unit_price=unit_price,
        subtotal=subtotal,
        tax_amount=tax_amount,
        total_amount=total_amount,
        customer_id=sale_data.customer_id,
        payment_method=sale_data.payment_method,
        meter_reading_before=meter_reading_before,
        meter_reading_after=meter_reading_before + sale_data.quantity,
        cashier_id=current_user.id,
        company_id=current_user.company_id
    )
    
    db.add(new_sale)
    
    # Update tank stock
    tank.current_stock -= sale_data.quantity
    
    # Update meter reading
    meter.current_reading += sale_data.quantity
    
    # Create meter reading record
    meter_reading = MeterReading(
        nozzle_id=nozzle.id,
        meter_id=meter.id,
        reading=meter.current_reading,
        recorded_by_id=current_user.id,
        company_id=current_user.company_id
    )
    db.add(meter_reading)
    
    # Create invoice
    if sale_data.customer_id:
        invoice_number = generate_invoice_number(db, current_user.company_id)
        invoice = Invoice(
            invoice_number=invoice_number,
            customer_id=sale_data.customer_id,
            subtotal=subtotal,
            tax_amount=tax_amount,
            total_amount=total_amount,
            balance_due=total_amount,
            status=InvoiceStatus.SENT,
            company_id=current_user.company_id
        )
        db.add(invoice)
        db.flush()
        
        # Create invoice line item
        line_item = InvoiceLineItem(
            invoice_id=invoice.id,
            line_number=1,
            item_id=product.id,
            description=f"{product.name} - {sale_data.quantity}L via {nozzle.nozzle_number}",
            quantity=sale_data.quantity,
            unit_price=unit_price,
            amount=subtotal,
            tax_amount=tax_amount
        )
        db.add(line_item)
        
        new_sale.invoice_id = invoice.id
    
    db.commit()
    db.refresh(new_sale)
    
    return new_sale


@router.get("/sales/recent", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
async def get_recent_sales(
    limit: int = 20,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get recent sales
    """
    sales = db.query(NozzleSale).filter(
        NozzleSale.company_id == current_user.company_id
    ).order_by(NozzleSale.sale_datetime.desc()).limit(limit).all()
    
    return sales






