"""
Dashboard API Routes
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any

from app.database import get_db
from app.models.user import User, UserRole
from app.models.nozzle import Nozzle, NozzleSale
from app.models.tank import Tank
from app.models.meter import Meter
from app.models.item import Item
from app.models.invoice import Invoice
from app.utils.security import get_current_active_user, check_permission

router = APIRouter()


@router.get("/nozzles", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
async def get_dashboard_nozzles(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> List[Dict[str, Any]]:
    """
    Get all nozzles with complete hierarchy information for dashboard
    NOZ-##, Meter #, Dispenser #, Island #, Tank #, Product, Price, Current Stock, Current Reading
    """
    nozzles = db.query(Nozzle).filter(
        Nozzle.company_id == current_user.company_id,
        Nozzle.is_active == True
    ).all()
    
    result = []
    for nozzle in nozzles:
        # Get meter
        meter = db.query(Meter).filter(Meter.id == nozzle.meter_id).first()
        
        # Get tank and product
        tank = db.query(Tank).filter(Tank.id == nozzle.tank_id).first()
        product = db.query(Item).filter(Item.id == tank.product_id).first() if tank else None
        
        # Get dispenser and island through meter
        dispenser = meter.dispenser if meter else None
        island = dispenser.island if dispenser else None
        station = island.station if island else None
        
        nozzle_data = {
            "nozzle_id": nozzle.id,
            "nozzle_number": nozzle.nozzle_number,
            "nozzle_name": nozzle.nozzle_name,
            "meter_id": meter.id if meter else None,
            "meter_number": meter.meter_number if meter else None,
            "meter_reading": float(meter.current_reading) if meter else 0,
            "dispenser_id": dispenser.id if dispenser else None,
            "dispenser_number": dispenser.dispenser_number if dispenser else None,
            "island_id": island.id if island else None,
            "island_number": island.island_number if island else None,
            "tank_id": tank.id if tank else None,
            "tank_number": tank.tank_number if tank else None,
            "tank_stock": float(tank.current_stock) if tank else 0,
            "product_id": product.id if product else None,
            "product_name": product.name if product else None,
            "product_price": float(product.unit_price) if product else 0,
            "station_name": station.station_name if station else None,
            "color_code": nozzle.color_code,
            "is_operational": nozzle.is_operational == "Y"
        }
        
        result.append(nozzle_data)
    
    return result


@router.get("/stats", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def get_dashboard_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get dashboard statistics
    """
    # Total sales today
    from datetime import datetime, date
    today = date.today()
    
    today_sales = db.query(func.sum(NozzleSale.total_amount)).filter(
        NozzleSale.company_id == current_user.company_id,
        func.date(NozzleSale.sale_datetime) == today
    ).scalar() or 0
    
    # Total invoices
    total_invoices = db.query(func.count(Invoice.id)).filter(
        Invoice.company_id == current_user.company_id
    ).scalar() or 0
    
    # Pending invoices
    pending_invoices = db.query(func.count(Invoice.id)).filter(
        Invoice.company_id == current_user.company_id,
        Invoice.balance_due > 0
    ).scalar() or 0
    
    # Active nozzles
    active_nozzles = db.query(func.count(Nozzle.id)).filter(
        Nozzle.company_id == current_user.company_id,
        Nozzle.is_operational == "Y",
        Nozzle.is_active == True
    ).scalar() or 0
    
    # Total customers
    from app.models.customer import Customer
    total_customers = db.query(func.count(Customer.id)).filter(
        Customer.company_id == current_user.company_id,
        Customer.is_deleted == False
    ).scalar() or 0
    
    # Total vendors
    from app.models.vendor import Vendor
    total_vendors = db.query(func.count(Vendor.id)).filter(
        Vendor.company_id == current_user.company_id,
        Vendor.is_deleted == False
    ).scalar() or 0
    
    # Total bills / accounts payable
    from app.models.bill import Bill
    total_bills = db.query(func.count(Bill.id)).filter(
        Bill.company_id == current_user.company_id,
        Bill.is_deleted == False
    ).scalar() or 0
    
    # Total accounts payable (unpaid bills)
    total_accounts_payable = db.query(func.sum(Bill.balance_due)).filter(
        Bill.company_id == current_user.company_id,
        Bill.is_deleted == False,
        Bill.balance_due > 0
    ).scalar() or 0
    
    return {
        "today_sales": float(today_sales),
        "total_invoices": total_invoices,
        "pending_invoices": pending_invoices,
        "active_nozzles": active_nozzles,
        "total_customers": total_customers,
        "total_vendors": total_vendors,
        "total_bills": total_bills,
        "total_accounts_payable": float(total_accounts_payable)
    }








