from __future__ import annotations

"""
Cashier POS API Routes
"""
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.websocket import (
    broadcast_meter_reading,
    broadcast_new_sale,
    broadcast_stock_update,
)
from app.database import get_db
from app.models.customer import Customer
from app.models.invoice import Invoice, InvoiceLineItem, InvoiceSource, InvoiceStatus
from app.models.item import Item, ItemType
from app.models.meter import Meter
from app.models.meter_reading import MeterReading
from app.models.nozzle import Nozzle, NozzleSale
from app.models.payment import PaymentMethod
from app.models.tank import Tank
from app.models.user import User, UserRole
from app.schemas.nozzle import NozzleSaleCreate, NozzleSaleResponse
from app.schemas.pos import POSFuelDetails, POSSaleCreate, POSSaleResponse, POSSaleSummary
from app.utils.auto_numbering import generate_customer_number
from app.utils.security import check_permission, get_current_active_user

router = APIRouter()


async def execute_pos_sale(
    sale_data: POSSaleCreate,
    current_user: User,
    db: Session,
) -> POSSaleResponse:
    """Unified handler that processes fuel/general POS sales"""
    company_id = current_user.company_id

    payment_method_value = (
        sale_data.payment_method.value
        if isinstance(sale_data.payment_method, PaymentMethod)
        else str(sale_data.payment_method).lower()
    )

    has_fuel = sale_data.fuel is not None
    has_general_items = len(sale_data.items) > 0

    if sale_data.sale_type == "fuel" and not has_fuel:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Fuel sale requires fuel details",
        )

    if sale_data.sale_type == "general" and not has_general_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="General sale requires product/service line items",
        )

    if not has_fuel and not has_general_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No sale items provided",
        )

    invoice_source = sale_data.invoice_source or (
        InvoiceSource.POS_MIXED
        if (has_fuel and has_general_items)
        else InvoiceSource.POS_FUEL
        if has_fuel
        else InvoiceSource.POS_GENERAL
    )

    # Customer resolution
    if sale_data.customer_id:
        customer = (
            db.query(Customer)
            .filter(
                Customer.id == sale_data.customer_id,
                Customer.company_id == company_id,
            )
            .first()
        )

        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found",
            )
    else:
        customer = get_or_create_walk_in_customer(db, company_id)

    # Build line items and validate stock
    line_entries: List[dict] = []
    subtotal = Decimal("0.00")
    discount_total = Decimal("0.00")
    tax_total = Decimal("0.00")
    line_amount_sum = Decimal("0.00")

    fuel_context: Optional[dict] = None

    if has_fuel and sale_data.fuel:
        fuel_details = sale_data.fuel

        nozzle = (
            db.query(Nozzle)
            .filter(
                Nozzle.id == fuel_details.nozzle_id,
                Nozzle.company_id == company_id,
            )
            .first()
        )
        if not nozzle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Nozzle not found"
            )

        if nozzle.is_operational != "Y":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Nozzle is not operational",
            )

        tank = db.query(Tank).filter(Tank.id == nozzle.tank_id).first()
        if not tank:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Tank not found"
            )

        product = db.query(Item).filter(Item.id == tank.product_id).first()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Fuel product not found"
            )

        meter = db.query(Meter).filter(Meter.id == nozzle.meter_id).first()
        if not meter:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Meter not found"
            )

        quantity = fuel_details.quantity
        if tank.current_stock < quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock. Available: {tank.current_stock}L",
            )

        unit_price = (
            fuel_details.unit_price
            if fuel_details.unit_price is not None
            else product.unit_price
        )
        amount = quantize_amount(quantity * unit_price)

        line_entries.append(
            {
                "item": product,
                "quantity": quantity,
                "unit_price": unit_price,
                "amount": amount,
                "discount_percent": Decimal("0"),
                "discount_amount": Decimal("0.00"),
                "tax_amount": Decimal("0.00"),
                "description": f"{product.name} - {quantity} {product.unit}",
                "is_fuel": True,
            }
        )

        subtotal += amount
        line_amount_sum += amount

        fuel_context = {
            "nozzle": nozzle,
            "tank": tank,
            "meter": meter,
            "product": product,
            "quantity": quantity,
            "unit_price": unit_price,
            "amount": amount,
            "meter_before": meter.current_reading,
            "sale_number": generate_sale_number(db, company_id),
        }

    if has_general_items:
        for line in sale_data.items:
            item = (
                db.query(Item)
                .filter(
                    Item.id == line.item_id,
                    Item.company_id == company_id,
                    Item.is_deleted == False,
                )
                .first()
            )
            if not item:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Item ID {line.item_id} not found",
                )

            if item.item_type == ItemType.GROUP:
                raise HTTPException(
                    status_code=status.HTTP_501_NOT_IMPLEMENTED,
                    detail="Group items are not yet supported in POS",
                )

            quantity = line.quantity
            unit_price = (
                line.unit_price if line.unit_price is not None else item.unit_price
            )
            base_amount = (
                quantize_amount(quantity * unit_price)
                if unit_price is not None
                else Decimal("0.00")
            )
            discount_percent = line.discount_percent or Decimal("0")
            if discount_percent < Decimal("0") or discount_percent > Decimal("100"):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Discount percent must be between 0 and 100",
                )
            discount_amount = Decimal("0.00")
            line_total = Decimal("0.00")

            if item.item_type == ItemType.DISCOUNT:
                discount_amount = abs(base_amount)
                line_total = discount_amount * Decimal("-1")
                discount_total += discount_amount
            elif item.item_type == ItemType.PAYMENT:
                line_total = quantize_amount(abs(base_amount)) * Decimal("-1")
            elif item.item_type == ItemType.SUBTOTAL:
                # Informational line only – do not impact totals
                base_amount = Decimal("0.00")
                line_total = Decimal("0.00")
                discount_percent = Decimal("0")
            else:
                if base_amount < Decimal("0.00"):
                    base_amount = abs(base_amount)
                discount_amount = (
                    quantize_amount(base_amount * (discount_percent / Decimal("100")))
                    if discount_percent
                    else Decimal("0.00")
                )
                line_total = quantize_amount(base_amount - discount_amount)

                subtotal += base_amount
                discount_total += discount_amount

                if (
                    item.item_type == ItemType.INVENTORY
                    and item.quantity_on_hand < quantity
                ):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Insufficient stock for {item.name}. Available: {item.quantity_on_hand}",
                    )

            line_amount_sum += line_total

            line_entries.append(
                {
                    "item": item,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "amount": line_total,
                    "discount_percent": discount_percent,
                    "discount_amount": discount_amount,
                    "tax_amount": Decimal("0.00"),
                    "description": line.description
                    or item.description
                    or item.name,
                    "is_fuel": False,
                }
            )

    total_raw = line_amount_sum + tax_total
    if total_raw < Decimal("0.00"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Total amount cannot be negative",
        )

    total_amount = quantize_amount(total_raw)

    invoice_number = generate_invoice_number(db, company_id)
    pos_receipt_number = (
        fuel_context["sale_number"]
        if fuel_context
        else generate_pos_receipt_number(db, company_id)
    )

    invoice = Invoice(
        invoice_number=invoice_number,
        customer_id=customer.id,
        subtotal=subtotal,
        tax_amount=tax_total,
        discount_amount=discount_total,
        total_amount=total_amount,
        balance_due=total_amount,
        status=InvoiceStatus.SENT,
        source=invoice_source,
        pos_receipt_number=pos_receipt_number,
        pos_session_id=sale_data.shift_session_id,
        company_id=company_id,
        memo=sale_data.memo,
        payment_terms=None,
    )

    db.add(invoice)
    db.flush()

    for idx, entry in enumerate(line_entries, start=1):
        line_item = InvoiceLineItem(
            invoice_id=invoice.id,
            line_number=idx,
            item_id=entry["item"].id,
            description=entry["description"],
            quantity=entry["quantity"],
            unit_price=entry["unit_price"],
            discount_percent=entry["discount_percent"],
            amount=entry["amount"],
            tax_amount=entry["tax_amount"],
        )
        db.add(line_item)

        # Adjust inventory for non-fuel inventory items
        if not entry["is_fuel"] and entry["item"].item_type == ItemType.INVENTORY:
            entry["item"].quantity_on_hand = quantize_amount(
                entry["item"].quantity_on_hand - entry["quantity"]
            )

    nozzle_sale_id = None
    nozzle_sale_number = None

    if fuel_context:
        tank: Tank = fuel_context["tank"]
        meter: Meter = fuel_context["meter"]
        quantity = fuel_context["quantity"]
        meter_before = fuel_context["meter_before"]
        sale_number = fuel_context["sale_number"]

        # Update physical readings
        tank.current_stock = quantize_amount(tank.current_stock - quantity)
        meter.current_reading = quantize_amount(meter.current_reading + quantity)

        meter_reading = MeterReading(
            nozzle_id=fuel_context["nozzle"].id,
            meter_id=meter.id,
            reading=meter.current_reading,
            recorded_by_id=current_user.id,
            company_id=company_id,
        )
        db.add(meter_reading)

        nozzle_sale = NozzleSale(
            sale_number=sale_number,
            nozzle_id=fuel_context["nozzle"].id,
            product_id=fuel_context["product"].id,
            quantity=quantity,
            unit_price=fuel_context["unit_price"],
            subtotal=fuel_context["amount"],
            tax_amount=Decimal("0.00"),
            total_amount=fuel_context["amount"],
            customer_id=customer.id,
            payment_method=payment_method_value,
            meter_reading_before=meter_before,
            meter_reading_after=meter.current_reading,
            cashier_id=current_user.id,
            notes=sale_data.memo,
            invoice_id=invoice.id,
            company_id=company_id,
            shift_session_id=sale_data.shift_session_id,
        )

        db.add(nozzle_sale)
        db.flush()

        nozzle_sale_id = nozzle_sale.id
        nozzle_sale_number = nozzle_sale.sale_number

        try:
            tank_nozzles = db.query(Nozzle).filter(Nozzle.tank_id == tank.id).all()
            nozzle_ids = [n.id for n in tank_nozzles]

            await broadcast_stock_update(
                company_id=company_id,
                tank_id=tank.id,
                new_stock=float(tank.current_stock),
                nozzle_ids=nozzle_ids,
            )

            await broadcast_meter_reading(
                company_id=company_id,
                nozzle_id=fuel_context["nozzle"].id,
                meter_id=meter.id,
                new_reading=float(meter.current_reading),
                nozzle_number=fuel_context["nozzle"].nozzle_number,
                meter_number=meter.meter_number,
            )

            await broadcast_new_sale(
                company_id=company_id,
                sale_data={
                    "id": nozzle_sale_id,
                    "sale_number": nozzle_sale_number,
                    "nozzle_id": fuel_context["nozzle"].id,
                    "nozzle_number": fuel_context["nozzle"].nozzle_number,
                    "tank_id": tank.id,
                    "meter_id": meter.id,
                    "quantity": float(quantity),
                    "total_amount": float(fuel_context["amount"]),
                    "timestamp": nozzle_sale.sale_datetime.isoformat()
                    if nozzle_sale.sale_datetime
                    else None,
                },
            )
        except Exception as exc:
            print(f"WebSocket broadcast error: {exc}")


def generate_sale_number(db: Session, company_id: int) -> str:
    """Generate unique sale number"""
    count = db.query(NozzleSale).filter(NozzleSale.company_id == company_id).count()
    return f"SALE-{count + 1:06d}"


def generate_invoice_number(db: Session, company_id: int) -> str:
    """Generate unique invoice number"""
    count = db.query(Invoice).filter(Invoice.company_id == company_id).count()
    return f"INV-{count + 1:06d}"


def generate_pos_receipt_number(db: Session, company_id: int) -> str:
    """Generate a unique POS receipt number"""
    count = db.query(Invoice).filter(
        Invoice.company_id == company_id,
        Invoice.pos_receipt_number.isnot(None)
    ).count()
    return f"POS-{count + 1:06d}"


def get_or_create_walk_in_customer(db: Session, company_id: int) -> Customer:
    """Ensure there's a default walk-in customer for anonymous POS sales"""
    walk_in = db.query(Customer).filter(
        Customer.company_id == company_id,
        Customer.display_name == "POS Walk-In"
    ).first()

    if walk_in:
        return walk_in

    customer_number = generate_customer_number(db)
    walk_in = Customer(
        customer_number=customer_number,
        display_name="POS Walk-In",
        company_name="POS Walk-In",
        company_id=company_id,
        is_tax_exempt=False,
        is_active=True
    )

    db.add(walk_in)
    db.flush()
    return walk_in


TWOPLACES = Decimal("0.01")


def quantize_amount(value: Decimal) -> Decimal:
    """Ensure currency values stay at 2 decimal places"""
    return value.quantize(TWOPLACES, rounding=ROUND_HALF_UP)


@router.post("/sale", response_model=NozzleSaleResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
async def create_nozzle_sale(
    sale_data: NozzleSaleCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Legacy fuel-only endpoint now delegates to unified POS pipeline"""
    try:
        payment_method_enum = PaymentMethod(sale_data.payment_method.lower())
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid payment method")

    pos_payload = POSSaleCreate(
        sale_type="fuel",
        customer_id=sale_data.customer_id,
        payment_method=payment_method_enum,
        reference_number=sale_data.reference_number,
        fuel=POSFuelDetails(
            nozzle_id=sale_data.nozzle_id,
            quantity=sale_data.quantity,
            unit_price=None
        ),
        memo=None,
        items=[]
    )

    pos_result = await execute_pos_sale(pos_payload, current_user, db)

    if not pos_result.nozzle_sale_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="POS sale did not generate a nozzle receipt"
        )

    nozzle_sale = db.query(NozzleSale).filter(
        NozzleSale.id == pos_result.nozzle_sale_id,
        NozzleSale.company_id == current_user.company_id
    ).first()

    if not nozzle_sale:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nozzle sale not found after processing"
        )

    return nozzle_sale


@router.post(
    "/pos",
    response_model=POSSaleResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))]
)
async def create_pos_sale(
    sale_data: POSSaleCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Universal POS endpoint for fuel/general/mixed invoices"""
    return await execute_pos_sale(sale_data, current_user, db)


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








