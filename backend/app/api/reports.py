"""
Reports API Routes
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Dict, Any, Optional
from datetime import date, datetime, timedelta
from decimal import Decimal

from app.database import get_db
from app.models.user import User, UserRole
from app.models.chart_of_accounts import ChartOfAccount, AccountType
from app.models.invoice import Invoice, InvoiceStatus
from app.models.customer import Customer
from app.models.vendor import Vendor
from app.models.nozzle import NozzleSale
from app.models.tank import Tank
from app.models.item import Item
from app.models.station import Station
from app.models.shift import ShiftSession
from app.models.tank_dip import TankDip
from app.models.meter import Meter
from app.utils.security import get_current_active_user, check_permission

router = APIRouter()


@router.get("/trial-balance", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def get_trial_balance(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> List[Dict[str, Any]]:
    """
    Get trial balance report - all accounts with debits/credits
    """
    accounts = db.query(ChartOfAccount).filter(
        ChartOfAccount.company_id == current_user.company_id,
        ChartOfAccount.is_active == True
    ).all()
    
    trial_balance = []
    total_debit = Decimal("0.00")
    total_credit = Decimal("0.00")
    
    for account in accounts:
        balance = float(account.current_balance)
        
        # Determine if debit or credit based on account type
        if account.account_type in [AccountType.ASSET, AccountType.EXPENSE]:
            debit = balance if balance > 0 else 0
            credit = abs(balance) if balance < 0 else 0
        else:  # LIABILITY, EQUITY, INCOME
            debit = abs(balance) if balance < 0 else 0
            credit = balance if balance > 0 else 0
        
        total_debit += Decimal(str(debit))
        total_credit += Decimal(str(credit))
        
        trial_balance.append({
            "account_code": account.account_code,
            "account_name": account.account_name,
            "account_type": account.account_type.value,
            "debit": debit,
            "credit": credit,
            "balance": balance
        })
    
    return trial_balance


@router.get("/balance-sheet", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def get_balance_sheet(
    as_of_date: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get balance sheet report - Assets, Liabilities, Equity
    """
    if not as_of_date:
        as_of_date = date.today()
    
    accounts = db.query(ChartOfAccount).filter(
        ChartOfAccount.company_id == current_user.company_id,
        ChartOfAccount.is_active == True
    ).all()
    
    assets = []
    liabilities = []
    equity = []
    
    total_assets = Decimal("0.00")
    total_liabilities = Decimal("0.00")
    total_equity = Decimal("0.00")
    
    for account in accounts:
        balance = Decimal(str(account.current_balance))
        
        account_data = {
            "account_code": account.account_code,
            "account_name": account.account_name,
            "balance": float(balance)
        }
        
        if account.account_type == AccountType.ASSET:
            assets.append(account_data)
            total_assets += balance
        elif account.account_type == AccountType.LIABILITY:
            liabilities.append(account_data)
            total_liabilities += balance
        elif account.account_type == AccountType.EQUITY:
            equity.append(account_data)
            total_equity += balance
    
    return {
        "as_of_date": as_of_date.isoformat(),
        "assets": {
            "accounts": assets,
            "total": float(total_assets)
        },
        "liabilities": {
            "accounts": liabilities,
            "total": float(total_liabilities)
        },
        "equity": {
            "accounts": equity,
            "total": float(total_equity)
        },
        "total_liabilities_and_equity": float(total_liabilities + total_equity)
    }


@router.get("/income-statement", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def get_income_statement(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get profit & loss report (income statement)
    """
    if not end_date:
        end_date = date.today()
    if not start_date:
        start_date = date(end_date.year, 1, 1)  # Start of year
    
    accounts = db.query(ChartOfAccount).filter(
        ChartOfAccount.company_id == current_user.company_id,
        ChartOfAccount.is_active == True
    ).all()
    
    income = []
    expenses = []
    cogs = []
    
    total_income = Decimal("0.00")
    total_expenses = Decimal("0.00")
    total_cogs = Decimal("0.00")
    
    for account in accounts:
        balance = Decimal(str(account.current_balance))
        
        account_data = {
            "account_code": account.account_code,
            "account_name": account.account_name,
            "balance": float(balance)
        }
        
        if account.account_type == AccountType.INCOME:
            income.append(account_data)
            total_income += balance
        elif account.account_type == AccountType.EXPENSE:
            expenses.append(account_data)
            total_expenses += balance
        elif account.account_type == AccountType.COST_OF_GOODS_SOLD:
            cogs.append(account_data)
            total_cogs += balance
    
    gross_profit = total_income - total_cogs
    net_income = gross_profit - total_expenses
    
    return {
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        },
        "income": {
            "accounts": income,
            "total": float(total_income)
        },
        "cost_of_goods_sold": {
            "accounts": cogs,
            "total": float(total_cogs)
        },
        "gross_profit": float(gross_profit),
        "expenses": {
            "accounts": expenses,
            "total": float(total_expenses)
        },
        "net_income": float(net_income)
    }


@router.get("/fuel-sales", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
async def get_fuel_sales_report(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get fuel sales analytics report
    """
    if not end_date:
        end_date = date.today()
    if not start_date:
        start_date = end_date - timedelta(days=30)
    
    # Get all sales in date range
    sales = db.query(NozzleSale).filter(
        and_(
            NozzleSale.company_id == current_user.company_id,
            func.date(NozzleSale.sale_datetime) >= start_date,
            func.date(NozzleSale.sale_datetime) <= end_date
        )
    ).all()
    
    total_sales = len(sales)
    total_quantity = sum([float(sale.quantity) for sale in sales])
    total_amount = sum([float(sale.grand_total) for sale in sales])
    
    return {
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        },
        "total_sales": total_sales,
        "total_quantity_liters": total_quantity,
        "total_amount": total_amount,
        "average_sale_amount": total_amount / total_sales if total_sales > 0 else 0
    }


@router.get("/tank-inventory", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
async def get_tank_inventory_report(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> List[Dict[str, Any]]:
    """
    Get current tank inventory status
    """
    tanks = db.query(Tank).filter(
        Tank.company_id == current_user.company_id
    ).all()
    
    inventory = []
    for tank in tanks:
        product = db.query(Item).filter(Item.id == tank.product_id).first()
        station = db.query(Station).filter(Station.id == tank.station_id).first()
        
        fill_percentage = (float(tank.current_stock) / float(tank.capacity)) * 100 if tank.capacity > 0 else 0
        
        inventory.append({
            "tank_number": tank.tank_number,
            "tank_name": tank.tank_name,
            "station_name": station.station_name if station else "N/A",
            "product_name": product.name if product else "N/A",
            "capacity": float(tank.capacity),
            "current_stock": float(tank.current_stock),
            "fill_percentage": fill_percentage,
            "min_level": float(tank.min_level) if tank.min_level else 0,
            "needs_refill": float(tank.current_stock) <= float(tank.min_level) if tank.min_level else False
        })
    
    return inventory


@router.get("/customer-balances", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def get_customer_balances(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> List[Dict[str, Any]]:
    """
    Get all customer balances (Accounts Receivable)
    """
    customers = db.query(Customer).filter(
        Customer.company_id == current_user.company_id,
        Customer.is_active == True
    ).all()
    
    balances = []
    total_ar = Decimal("0.00")
    
    for customer in customers:
        if float(customer.current_balance) != 0:
            balances.append({
                "customer_number": customer.customer_number,
                "display_name": customer.display_name,
                "balance": float(customer.current_balance),
                "email": customer.email,
                "phone": customer.phone
            })
            total_ar += customer.current_balance
    
    return balances


@router.get("/vendor-balances", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def get_vendor_balances(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> List[Dict[str, Any]]:
    """
    Get all vendor balances (Accounts Payable)
    """
    vendors = db.query(Vendor).filter(
        Vendor.company_id == current_user.company_id,
        Vendor.is_active == True
    ).all()
    
    balances = []
    total_ap = Decimal("0.00")
    
    for vendor in vendors:
        if float(vendor.current_balance) != 0:
            balances.append({
                "vendor_number": vendor.vendor_number,
                "display_name": vendor.display_name,
                "balance": float(vendor.current_balance),
                "email": vendor.email,
                "phone": vendor.phone
            })
            total_ap += vendor.current_balance
    
    return balances


@router.get("/shift-summary", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
async def get_shift_summary_report(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    cashier_id: Optional[int] = None,
    station_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get comprehensive shift summary report with cashier performance
    """
    if not end_date:
        end_date = date.today()
    if not start_date:
        start_date = end_date - timedelta(days=7)
    
    # Build query for shift sessions
    query = db.query(ShiftSession).filter(
        ShiftSession.company_id == current_user.company_id,
        func.date(ShiftSession.opened_at) >= start_date,
        func.date(ShiftSession.opened_at) <= end_date
    )
    
    if cashier_id:
        query = query.filter(ShiftSession.cashier_id == cashier_id)
    if station_id:
        query = query.filter(ShiftSession.station_id == station_id)
    
    sessions = query.all()
    
    # Calculate session totals
    session_data = []
    total_cash_expected = Decimal("0.00")
    total_cash_counted = Decimal("0.00")
    total_variance = Decimal("0.00")
    
    # Group by cashier
    cashier_summary = {}
    
    for session in sessions:
        # Calculate sales for this session
        sales = db.query(NozzleSale).filter(
            NozzleSale.shift_session_id == session.id
        ).all()
        
        total_sales = sum([Decimal(str(s.grand_total)) for s in sales])
        total_liters = sum([Decimal(str(s.quantity)) for s in sales])
        
        cash_expected = session.closing_cash_expected or Decimal("0.00")
        cash_counted = session.closing_cash_counted or Decimal("0.00")
        variance = session.cash_variance or Decimal("0.00")
        
        total_cash_expected += cash_expected
        total_cash_counted += cash_counted
        total_variance += variance
        
        # Cashier summary
        cashier_name = session.cashier.full_name if session.cashier else "Unknown"
        if cashier_name not in cashier_summary:
            cashier_summary[cashier_name] = {
                "sessions": 0,
                "total_sales": 0,
                "total_liters": 0,
                "cash_variance": 0,
                "variance_percentage": 0
            }
        
        cashier_summary[cashier_name]["sessions"] += 1
        cashier_summary[cashier_name]["total_sales"] += float(total_sales)
        cashier_summary[cashier_name]["total_liters"] += float(total_liters)
        cashier_summary[cashier_name]["cash_variance"] += float(variance)
        
        session_data.append({
            "id": session.id,
            "cashier_name": cashier_name,
            "station_name": session.station.station_name if session.station else "Unknown",
            "opened_at": session.opened_at.isoformat(),
            "closed_at": session.closed_at.isoformat() if session.closed_at else None,
            "status": session.status,
            "total_sales": float(total_sales),
            "total_liters": float(total_liters),
            "cash_expected": float(cash_expected),
            "cash_counted": float(cash_counted),
            "variance": float(variance)
        })
    
    # Calculate variance percentages for cashiers
    for cashier in cashier_summary.values():
        if cashier["total_sales"] > 0:
            cashier["variance_percentage"] = (cashier["cash_variance"] / cashier["total_sales"]) * 100
    
    return {
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        },
        "summary": {
            "total_sessions": len(sessions),
            "total_cash_expected": float(total_cash_expected),
            "total_cash_counted": float(total_cash_counted),
            "total_variance": float(total_variance),
            "variance_percentage": (float(total_variance) / float(total_cash_expected) * 100) if total_cash_expected > 0 else 0
        },
        "by_cashier": cashier_summary,
        "sessions": session_data
    }


@router.get("/tank-dip-variance", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def get_tank_dip_variance_report(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    tank_id: Optional[int] = None,
    variance_type: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get tank dip variance analysis report - tracks fuel gains and losses
    """
    if not end_date:
        end_date = date.today()
    if not start_date:
        start_date = end_date - timedelta(days=30)
    
    # Build query
    query = db.query(TankDip).filter(
        TankDip.company_id == current_user.company_id,
        func.date(TankDip.reading_date) >= start_date,
        func.date(TankDip.reading_date) <= end_date
    )
    
    if tank_id:
        query = query.filter(TankDip.tank_id == tank_id)
    if variance_type:
        query = query.filter(TankDip.variance_type == variance_type.upper())
    
    dips = query.all()
    
    # Calculate totals
    total_gain_qty = Decimal("0.00")
    total_loss_qty = Decimal("0.00")
    total_gain_value = Decimal("0.00")
    total_loss_value = Decimal("0.00")
    
    # Group by tank
    tank_summary = {}
    dip_details = []
    
    for dip in dips:
        tank = dip.tank
        tank_name = tank.tank_name if tank else "Unknown"
        product_name = tank.product.name if tank and tank.product else "Unknown"
        
        if tank_name not in tank_summary:
            tank_summary[tank_name] = {
                "product": product_name,
                "dips": 0,
                "total_gain_qty": 0,
                "total_loss_qty": 0,
                "total_gain_value": 0,
                "total_loss_value": 0,
                "net_variance_qty": 0,
                "net_variance_value": 0
            }
        
        tank_summary[tank_name]["dips"] += 1
        
        variance_qty = Decimal(str(dip.variance_quantity))
        variance_val = Decimal(str(dip.variance_value))
        
        if dip.variance_type == "GAIN":
            total_gain_qty += variance_qty
            total_gain_value += variance_val
            tank_summary[tank_name]["total_gain_qty"] += float(variance_qty)
            tank_summary[tank_name]["total_gain_value"] += float(variance_val)
        else:
            total_loss_qty += abs(variance_qty)
            total_loss_value += abs(variance_val)
            tank_summary[tank_name]["total_loss_qty"] += float(abs(variance_qty))
            tank_summary[tank_name]["total_loss_value"] += float(abs(variance_val))
        
        # Update net variance
        tank_summary[tank_name]["net_variance_qty"] = (
            tank_summary[tank_name]["total_gain_qty"] - tank_summary[tank_name]["total_loss_qty"]
        )
        tank_summary[tank_name]["net_variance_value"] = (
            tank_summary[tank_name]["total_gain_value"] - tank_summary[tank_name]["total_loss_value"]
        )
        
        dip_details.append({
            "id": dip.id,
            "tank_name": tank_name,
            "product_name": product_name,
            "reading_date": dip.reading_date.isoformat(),
            "system_quantity": float(dip.system_quantity),
            "measured_quantity": float(dip.measured_quantity),
            "variance_quantity": float(dip.variance_quantity),
            "variance_value": float(dip.variance_value),
            "variance_type": dip.variance_type,
            "adjustment_posted": dip.adjustment_posted,
            "recorded_by": dip.recorded_by_user.full_name if dip.recorded_by_user else "Unknown"
        })
    
    return {
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        },
        "summary": {
            "total_dips": len(dips),
            "total_gain_quantity_liters": float(total_gain_qty),
            "total_loss_quantity_liters": float(total_loss_qty),
            "total_gain_value": float(total_gain_value),
            "total_loss_value": float(total_loss_value),
            "net_variance_quantity": float(total_gain_qty - total_loss_qty),
            "net_variance_value": float(total_gain_value - total_loss_value)
        },
        "by_tank": tank_summary,
        "dips": dip_details
    }


@router.get("/meter-readings", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def get_meter_readings_report(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    meter_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get meter readings and dispensing activity report
    """
    meters_query = db.query(Meter).filter(Meter.company_id == current_user.company_id)
    
    if meter_id:
        meters_query = meters_query.filter(Meter.id == meter_id)
    
    meters = meters_query.all()
    
    meter_data = []
    total_liters = Decimal("0.00")
    
    for meter in meters:
        # Get sales via nozzles connected to this meter
        from app.models.nozzle import Nozzle
        nozzles = db.query(Nozzle).filter(Nozzle.meter_id == meter.id).all()
        
        meter_sales = []
        for nozzle in nozzles:
            sales_query = db.query(NozzleSale).filter(NozzleSale.nozzle_id == nozzle.id)
            
            if start_date and end_date:
                sales_query = sales_query.filter(
                    func.date(NozzleSale.sale_datetime) >= start_date,
                    func.date(NozzleSale.sale_datetime) <= end_date
                )
            
            meter_sales.extend(sales_query.all())
        
        total_sales_count = len(meter_sales)
        meter_liters = sum([Decimal(str(s.quantity)) for s in meter_sales])
        meter_amount = sum([Decimal(str(s.grand_total)) for s in meter_sales])
        
        total_liters += meter_liters
        
        meter_data.append({
            "meter_number": meter.meter_number,
            "meter_name": meter.meter_name,
            "current_reading": float(meter.current_reading),
            "last_reset_date": meter.last_reset_date.isoformat() if meter.last_reset_date else None,
            "reset_count": meter.reset_count,
            "total_sales": total_sales_count,
            "total_liters": float(meter_liters),
            "total_amount": float(meter_amount),
            "is_active": meter.is_active
        })
    
    return {
        "period": {
            "start_date": start_date.isoformat() if start_date else None,
            "end_date": end_date.isoformat() if end_date else None
        },
        "summary": {
            "total_meters": len(meters),
            "total_liters_dispensed": float(total_liters)
        },
        "meters": meter_data
    }


@router.get("/sales-by-nozzle", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
async def get_sales_by_nozzle_report(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    station_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get sales breakdown by nozzle - shows which nozzles are most active
    """
    from app.models.nozzle import Nozzle
    
    if not end_date:
        end_date = date.today()
    if not start_date:
        start_date = end_date - timedelta(days=7)
    
    # Get all nozzles
    nozzles_query = db.query(Nozzle).filter(Nozzle.company_id == current_user.company_id)
    
    if station_id:
        # Filter by station through island -> dispenser -> nozzle relationship
        from app.models.dispenser import Dispenser
        from app.models.island import Island
        
        nozzles_query = nozzles_query.join(Dispenser).join(Island).filter(
            Island.station_id == station_id
        )
    
    nozzles = nozzles_query.all()
    
    nozzle_data = []
    total_transactions = 0
    total_liters = Decimal("0.00")
    total_amount = Decimal("0.00")
    
    for nozzle in nozzles:
        sales = db.query(NozzleSale).filter(
            NozzleSale.nozzle_id == nozzle.id,
            func.date(NozzleSale.sale_datetime) >= start_date,
            func.date(NozzleSale.sale_datetime) <= end_date
        ).all()
        
        nozzle_transactions = len(sales)
        nozzle_liters = sum([Decimal(str(s.quantity)) for s in sales])
        nozzle_amount = sum([Decimal(str(s.grand_total)) for s in sales])
        
        total_transactions += nozzle_transactions
        total_liters += nozzle_liters
        total_amount += nozzle_amount
        
        nozzle_data.append({
            "nozzle_number": nozzle.nozzle_number,
            "nozzle_name": nozzle.nozzle_name,
            "product_name": nozzle.product.name if nozzle.product else "Unknown",
            "station_name": nozzle.dispenser.island.station.station_name if nozzle.dispenser and nozzle.dispenser.island and nozzle.dispenser.island.station else "Unknown",
            "total_transactions": nozzle_transactions,
            "total_liters": float(nozzle_liters),
            "total_amount": float(nozzle_amount),
            "average_sale_amount": float(nozzle_amount / nozzle_transactions) if nozzle_transactions > 0 else 0,
            "is_active": nozzle.is_active
        })
    
    # Sort by total amount descending
    nozzle_data.sort(key=lambda x: x["total_amount"], reverse=True)
    
    return {
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        },
        "summary": {
            "total_nozzles": len(nozzles),
            "total_transactions": total_transactions,
            "total_liters": float(total_liters),
            "total_amount": float(total_amount)
        },
        "nozzles": nozzle_data
    }


@router.get("/daily-summary", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
async def get_daily_summary_report(
    report_date: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get comprehensive daily summary - All key metrics in one report
    """
    if not report_date:
        report_date = date.today()
    
    # Sales
    sales = db.query(NozzleSale).filter(
        NozzleSale.company_id == current_user.company_id,
        func.date(NozzleSale.sale_datetime) == report_date
    ).all()
    
    total_sales_amount = sum([Decimal(str(s.grand_total)) for s in sales])
    total_liters = sum([Decimal(str(s.quantity)) for s in sales])
    
    # Sales by product
    product_sales = {}
    for sale in sales:
        product_name = sale.product.name if sale.product else "Unknown"
        if product_name not in product_sales:
            product_sales[product_name] = {
                "transactions": 0,
                "liters": 0,
                "amount": 0
            }
        product_sales[product_name]["transactions"] += 1
        product_sales[product_name]["liters"] += float(sale.quantity)
        product_sales[product_name]["amount"] += float(sale.grand_total)
    
    # Shifts
    shifts = db.query(ShiftSession).filter(
        ShiftSession.company_id == current_user.company_id,
        func.date(ShiftSession.opened_at) == report_date
    ).all()
    
    total_variance = sum([Decimal(str(s.cash_variance or 0)) for s in shifts])
    
    # Dips
    dips = db.query(TankDip).filter(
        TankDip.company_id == current_user.company_id,
        func.date(TankDip.reading_date) == report_date
    ).all()
    
    total_gain = sum([Decimal(str(d.variance_value)) for d in dips if d.variance_type == "GAIN"])
    total_loss = sum([abs(Decimal(str(d.variance_value))) for d in dips if d.variance_type == "LOSS"])
    
    # Current tank levels
    tanks = db.query(Tank).filter(Tank.company_id == current_user.company_id).all()
    
    tank_status = []
    low_stock_alerts = []
    
    for tank in tanks:
        current_stock = Decimal(str(tank.current_stock))
        capacity = Decimal(str(tank.capacity))
        fill_percentage = (current_stock / capacity * 100) if capacity > 0 else 0
        
        tank_info = {
            "tank_name": tank.tank_name,
            "product": tank.product.name if tank.product else "Unknown",
            "current_stock": float(current_stock),
            "capacity": float(capacity),
            "fill_percentage": float(fill_percentage)
        }
        
        tank_status.append(tank_info)
        
        # Alert if below 20%
        if fill_percentage < 20:
            low_stock_alerts.append(tank_info)
    
    return {
        "date": report_date.isoformat(),
        "sales": {
            "total_transactions": len(sales),
            "total_liters": float(total_liters),
            "total_amount": float(total_sales_amount),
            "average_sale": float(total_sales_amount / len(sales)) if len(sales) > 0 else 0,
            "by_product": product_sales
        },
        "shifts": {
            "total_shifts": len(shifts),
            "active_shifts": len([s for s in shifts if s.status == "OPEN"]),
            "closed_shifts": len([s for s in shifts if s.status == "CLOSED"]),
            "total_cash_variance": float(total_variance)
        },
        "dips": {
            "total_readings": len(dips),
            "total_gain": float(total_gain),
            "total_loss": float(total_loss),
            "net_variance": float(total_gain - total_loss)
        },
        "tanks": tank_status,
        "alerts": {
            "low_stock_tanks": low_stock_alerts
        }
    }
