"""
Filling Station Management System (FSMS) - Main Application
FastAPI backend with QuickBooks-style accounting
"""
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from app.database import engine, Base
from app.utils.schema_patches import apply_schema_patches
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
    fund_transfers,
    tax,
    company,
    bills,
    payments,
    users,
    shifts,
    tank_dips,
    subscriptions,
    domains,
)

# Create database tables
Base.metadata.create_all(bind=engine)
apply_schema_patches(engine)

# Initialize FastAPI app
app = FastAPI(
    title="Filling Station Management System (FSMS)",
    description="World-class ERP for Filling Stations with QuickBooks-style Accounting",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    redirect_slashes=True,  # Enable redirects (CORS headers are handled by middleware)
)

# Add root endpoint for health check
@app.get("/")
def root():
    return {
        "message": "Filling Station Management System API",
        "version": "2.0.0",
        "status": "running",
        "docs": "/api/docs",
    }

# CORS allowed origins
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3001"
]

# Custom middleware to ensure CORS headers on all responses (including redirects and errors)
# This ensures CORS headers are present even on error responses
import logging


logger = logging.getLogger("uvicorn.error")


class CORSHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        origin = request.headers.get("origin")
        
        # Handle CORS preflight requests
        if request.method == "OPTIONS":
            from fastapi.responses import Response
            response = Response()
            if origin:
                response.headers["Access-Control-Allow-Origin"] = origin
            else:
                response.headers["Access-Control-Allow-Origin"] = "*"
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH, HEAD"
            response.headers["Access-Control-Allow-Headers"] = "*"
            response.headers["Access-Control-Allow-Credentials"] = "false"
            response.headers["Access-Control-Max-Age"] = "3600"
            return response
        
        # Process the request
        try:
            response = await call_next(request)
        except Exception as e:
            logger.exception(
                "Unhandled exception while processing %s %s",
                request.method,
                request.url,
            )
            # If an exception occurs, create an error response with CORS headers
            from fastapi.responses import JSONResponse
            response = JSONResponse(
                status_code=500,
                content={"detail": "Internal server error"}
            )
        
        # Add CORS headers to all responses (including redirects and errors)
        # This is important because redirects and errors might not include CORS headers
        if origin:
            response.headers["Access-Control-Allow-Origin"] = origin
        else:
            response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Credentials"] = "false"  # Must be false with "*"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH, HEAD"
        response.headers["Access-Control-Allow-Headers"] = "*"
        response.headers["Access-Control-Expose-Headers"] = "*"
        response.headers["Access-Control-Max-Age"] = "3600"
        
        return response

# Add FastAPI CORS middleware first (runs innermost)
# Allow all origins for development (change in production to specific origins)
# Note: allow_credentials must be False when using allow_origins=["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=False,  # Must be False when using "*" for origins
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
    expose_headers=["*"],  # Expose all headers
    max_age=3600,
)

# Add custom CORS middleware LAST (runs FIRST/outermost to handle OPTIONS and ensure headers on all responses)
# This must be last so it runs first and handles CORS preflight (OPTIONS) requests
app.add_middleware(CORSHeadersMiddleware)

# Add tenant resolver middleware (runs after CORS)
from app.middleware.tenant_resolver import TenantResolverMiddleware
app.add_middleware(TenantResolverMiddleware)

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
app.include_router(fund_transfers.router, prefix="/api/fund-transfers", tags=["Fund Transfers"])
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
app.include_router(subscriptions.router, prefix="/api/subscriptions", tags=["Subscriptions & Billing"])
app.include_router(domains.router, prefix="/api/domains", tags=["Domain Management"])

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
