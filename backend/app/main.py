"""
Filling Station Management System (FSMS) - Main Application
FastAPI backend with QuickBooks-style accounting
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.api import (
    auth,
    customers,
    vendors,
    items,
    invoices,
    cashier,
    dashboard,
    reports,
    websocket,
    stations,
    tanks,
    islands,
    dispensers,
    nozzles,
    meters,
    chart_of_accounts,
    bank_accounts,
    employees,
    payroll,
    journal_entries,
    tax,
    company,
    bills,
    payments,
    users,
    shifts,
    tank_dips,
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Filling Station Management System (FSMS)",
    description="World-class ERP for Filling Stations with QuickBooks-style Accounting",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(company.router, prefix="/api/companies", tags=["Companies"])
app.include_router(customers.router, prefix="/api/customers", tags=["Customers"])
app.include_router(vendors.router, prefix="/api/vendors", tags=["Vendors"])
app.include_router(employees.router, prefix="/api/employees", tags=["Employees"])
app.include_router(payroll.router, prefix="/api/payroll", tags=["Payroll"])
app.include_router(items.router, prefix="/api/items", tags=["Products & Services"])
app.include_router(chart_of_accounts.router, prefix="/api/chart-of-accounts", tags=["Chart of Accounts"])
app.include_router(bank_accounts.router, prefix="/api/bank-accounts", tags=["Bank Accounts"])
app.include_router(journal_entries.router, prefix="/api/journal-entries", tags=["Journal Entries"])
app.include_router(invoices.router, prefix="/api/invoices", tags=["Invoices"])
app.include_router(bills.router, prefix="/api/bills", tags=["Bills"])
app.include_router(payments.router, prefix="/api/payments", tags=["Payments"])
app.include_router(tax.router, prefix="/api/taxes", tags=["Taxes"])
app.include_router(stations.router, prefix="/api/stations", tags=["Stations"])
app.include_router(islands.router, prefix="/api/islands", tags=["Islands"])
app.include_router(dispensers.router, prefix="/api/dispensers", tags=["Dispensers"])
app.include_router(meters.router, prefix="/api/meters", tags=["Meters"])
app.include_router(nozzles.router, prefix="/api/nozzles", tags=["Nozzles"])
app.include_router(tanks.router, prefix="/api/tanks", tags=["Tanks"])
app.include_router(shifts.router, prefix="/api/shifts", tags=["Shift Management"])
app.include_router(tank_dips.router, prefix="/api/tank-dips", tags=["Tank Dip Readings"])
app.include_router(cashier.router, prefix="/api/cashier", tags=["POS/Cashier"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])
app.include_router(websocket.router, prefix="/api/ws", tags=["WebSocket"])

@app.get("/")
def root():
    return {
        "message": "Filling Station Management System API",
        "version": "2.0.0",
        "docs": "/api/docs",
        "features": [
            "Multi-Station Support",
            "Role-Based Access Control (Admin/Accountant/Cashier)",
            "Nozzle-based POS System",
            "24-Hour Shift Management",
            "Real-time Stock & Meter Sync",
            "Tank Dip Reconciliation",
            "QuickBooks-style Accounting",
            "Comprehensive Reporting",
        ]
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "database": "connected"}
