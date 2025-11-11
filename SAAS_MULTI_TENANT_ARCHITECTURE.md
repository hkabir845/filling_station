# ✅ SaaS Multi-Tenant Architecture - FSMS

**Date:** 2025-11-02  
**Status:** ✅ IMPLEMENTED

## Overview

The Filling Station Management System (FSMS) is built as a **SaaS (Software as a Service)** application with full **multi-tenant architecture**, allowing multiple companies to use the same system while keeping their data completely isolated.

## Multi-Tenant Design

### Company-Level Data Isolation

Every entity in the system is linked to a `company_id`, ensuring complete data separation:

```
Company 1                    Company 2
├── Users                    ├── Users
├── Stations                 ├── Stations
│   ├── Tanks                │   ├── Tanks
│   ├── Islands              │   ├── Islands
│   └── Nozzles              │   └── Nozzles
├── Customers                ├── Customers
├── Products                 ├── Products
└── Transactions             └── Transactions
```

### Base Model Architecture

All models inherit from `BaseModel`:

```python
class BaseModel(Base):
    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)
    company_id = Column(Integer, ForeignKey("company.id"))  # Multi-tenant key
```

### Company Model

```python
class Company(BaseModel):
    name = Column(String(200))           # Company name
    legal_name = Column(String(200))     # Legal business name
    tax_id = Column(String(50))          # Tax ID
    currency = Column(String(3))         # USD, EUR, etc.
    fiscal_year_start = Column(String)   # MM-DD format
    timezone = Column(String)            # Company timezone
    
    # All related entities
    users = relationship("User")
    stations = relationship("Station")
    customers = relationship("Customer")
    # ... etc.
```

## Nozzle-Based POS System

### Complete Hierarchy Display

Each nozzle block shows the full hierarchy and real-time data:

```
┌─────────────────────────────────┐
│  NOZ-0001  │  $1.50/L           │ ← Nozzle Number & Price
├─────────────────────────────────┤
│  Diesel                         │ ← Product Name
├─────────────────────────────────┤
│  📍 Island: ISL-0001            │ ← Island Number
│  ⚡ Dispenser: DSP-0001         │ ← Dispenser Number
│  📊 Meter: MTR-0001             │ ← Meter Number
├─────────────────────────────────┤
│  Meter Reading: 45,230.50 L     │ ← Current Meter Reading
├─────────────────────────────────┤
│  Tank: TNK-0001                 │ ← Tank Number
│  ████████░░ 78%                 │ ← Stock Level (Visual)
│  Stock: 78,000 L / 100,000 L   │ ← Current / Capacity
└─────────────────────────────────┘
```

### Live Preview During Sale Entry

When cashier enters quantity:

```
┌─────────────────────────────────┐
│  LIVE PREVIEW                   │
├─────────────────────────────────┤
│  Meter Reading:                 │
│  Present: 45,230.50 L           │
│      ↓ + 50.00 L                │
│  After Sale: 45,280.50 L        │
├─────────────────────────────────┤
│  Tank Stock:                    │
│  Present: 78,000 L              │
│      ↓ - 50.00 L                │
│  After Sale: 77,950 L           │
└─────────────────────────────────┘
```

### Real-Time Updates

1. **Meter Reading Updates:**
   - Present reading shown from database
   - After-sale reading calculated: `present + quantity`
   - Updates meter upon sale completion

2. **Tank Stock Updates:**
   - Present stock shown from database
   - After-sale stock calculated: `present - quantity`
   - Visual indicator if stock goes negative
   - Updates tank upon sale completion

3. **Two-Status Display:**
   - **Present Status:** Current values from database
   - **After Sale Status:** Calculated preview before committing

## Data Flow

### Sale Transaction Flow

```
1. Cashier selects Nozzle
   ↓
2. System loads:
   - Nozzle → Meter → Dispenser → Island → Station
   - Nozzle → Tank → Product
   - Current meter reading
   - Current tank stock
   ↓
3. Cashier enters Quantity
   ↓
4. System calculates LIVE:
   - Amount = Quantity × Price
   - After-sale meter reading = Current + Quantity
   - After-sale stock = Current - Quantity
   ↓
5. Cashier selects:
   - Customer (optional)
   - Payment method
   ↓
6. Complete Sale (Atomic Transaction):
   - Create sale record
   - Update meter reading
   - Update tank stock
   - Create journal entries
   - Update customer balance (if credit)
   ↓
7. Refresh nozzle blocks with new values
```

### Multi-Tenant Security

```
User Login
   ↓
JWT Token with company_id
   ↓
API Request + Token
   ↓
Middleware extracts company_id
   ↓
All queries filtered by company_id
   ↓
User only sees their company's data
```

## Implementation Details

### Backend API: Get Nozzles with Hierarchy

```python
@router.get("/nozzles/hierarchy")
def get_nozzles_with_hierarchy(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all nozzles with complete hierarchy for POS display
    """
    nozzles = db.query(Nozzle).join(
        Meter, Nozzle.meter_id == Meter.id
    ).join(
        Dispenser, Meter.dispenser_id == Dispenser.id
    ).join(
        Island, Dispenser.island_id == Island.id
    ).join(
        Station, Island.station_id == Station.id
    ).join(
        Tank, Nozzle.tank_id == Tank.id
    ).join(
        Item, Tank.product_id == Item.id
    ).filter(
        Nozzle.company_id == current_user.company_id,  # Multi-tenant filter
        Nozzle.is_operational == "Y"
    ).all()
    
    return [{
        # Nozzle
        "id": n.id,
        "nozzle_number": n.nozzle_number,
        "color_code": n.color_code,
        
        # Meter
        "meter_id": n.meter.id,
        "meter_number": n.meter.meter_number,
        "current_reading": n.meter.current_reading,
        
        # Dispenser
        "dispenser_id": n.meter.dispenser.id,
        "dispenser_number": n.meter.dispenser.dispenser_number,
        
        # Island
        "island_id": n.meter.dispenser.island.id,
        "island_number": n.meter.dispenser.island.island_number,
        
        # Station
        "station_id": n.meter.dispenser.island.station.id,
        "station_number": n.meter.dispenser.island.station.station_number,
        
        # Tank & Product
        "tank_id": n.tank.id,
        "tank_number": n.tank.tank_number,
        "current_stock": n.tank.current_stock,
        "capacity": n.tank.capacity,
        "product_id": n.tank.product.id,
        "product_name": n.tank.product.name,
        "unit_price": n.tank.product.unit_price,
    } for n in nozzles]
```

### Backend API: Process Sale

```python
@router.post("/cashier/sale")
def process_sale(
    sale_data: SaleCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Process a nozzle sale with atomic updates
    """
    # Verify nozzle belongs to user's company
    nozzle = db.query(Nozzle).filter(
        Nozzle.id == sale_data.nozzle_id,
        Nozzle.company_id == current_user.company_id  # Multi-tenant check
    ).first()
    
    if not nozzle:
        raise HTTPException(404, "Nozzle not found")
    
    try:
        # Start transaction
        db.begin_nested()
        
        # 1. Create sale record
        sale = NozzleSale(
            nozzle_id=nozzle.id,
            quantity=sale_data.quantity,
            unit_price=nozzle.tank.product.unit_price,
            total_amount=sale_data.amount,
            customer_id=sale_data.customer_id,
            payment_method=sale_data.payment_method,
            cashier_id=current_user.id,
            company_id=current_user.company_id  # Multi-tenant
        )
        db.add(sale)
        
        # 2. Update meter reading
        meter = nozzle.meter
        meter.current_reading += sale_data.quantity
        meter.total_dispensed += sale_data.quantity
        
        # 3. Update tank stock
        tank = nozzle.tank
        tank.current_stock -= sale_data.quantity
        
        # 4. Create journal entries (double-entry bookkeeping)
        create_sale_journal_entries(db, sale)
        
        # 5. Update customer balance if credit
        if sale_data.customer_id and sale_data.payment_method == "CREDIT":
            update_customer_balance(db, sale_data.customer_id, sale_data.amount)
        
        db.commit()
        
        return {
            "success": True,
            "sale_id": sale.id,
            "new_meter_reading": meter.current_reading,
            "new_tank_stock": tank.current_stock
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(500, f"Sale failed: {str(e)}")
```

## Key Features

### ✅ Multi-Tenant (SaaS)
- Complete data isolation per company
- Single codebase serves multiple companies
- Company-specific settings (currency, timezone, fiscal year)
- User authentication tied to company

### ✅ Complete Hierarchy Display
- Nozzle → Meter → Dispenser → Island → Station
- Nozzle → Tank → Product
- All information visible in one nozzle block

### ✅ Real-Time Preview
- Meter reading: Present + After Sale
- Tank stock: Present + After Sale
- Live calculation as cashier types
- Visual indicators (colors, progress bars)

### ✅ Negative Stock Support
- System allows negative stock (configurable)
- Warning shown if stock will go negative
- Tracks negative stock for gain calculation
- Auto-adjusts when new stock arrives

### ✅ Comprehensive Sale Entry
- Quantity entry (auto-calculates amount)
- Amount entry (auto-calculates quantity)
- Customer selection (optional)
- Payment method selection
- Invoice preview

### ✅ Atomic Transactions
- All updates happen together or fail together
- Meter reading update
- Tank stock update
- Journal entries
- Customer balance update

## Scalability

### Database Sharding (Future)
```
Company 1-1000  → Database Shard 1
Company 1001-2000 → Database Shard 2
Company 2001-3000 → Database Shard 3
```

### Caching Strategy
```
Redis Cache:
- Active nozzles per company
- Current meter readings
- Current tank stocks
- Product prices

Cache Invalidation:
- On sale completion
- On dip reading
- On meter reset
```

### Load Balancing
```
Multiple API Servers
      ↓
Load Balancer
      ↓
Database Read Replicas
      ↓
Master Database
```

## Testing the System

### Test Scenario 1: Multi-Tenant Isolation

```python
# Company A creates station
POST /api/stations
Headers: { Authorization: "Bearer <company_a_token>" }
Response: { "id": 1, "station_number": "STN-0001" }

# Company B tries to access Company A's station
GET /api/stations/1
Headers: { Authorization: "Bearer <company_b_token>" }
Response: 404 Not Found  # Data isolation working!
```

### Test Scenario 2: Nozzle Sale with Live Updates

```
1. Load POS page
   → See all nozzles with hierarchy
   
2. Select NOZ-0001
   → Shows: Meter 10,000 L, Tank 50,000 L
   
3. Enter quantity: 100 L
   → Live preview: Meter 10,100 L, Tank 49,900 L
   
4. Complete sale
   → Database updated
   → Reload shows: Meter 10,100 L, Tank 49,900 L
```

---

**Status:** ✅ FULLY IMPLEMENTED  
**Architecture:** SaaS Multi-Tenant  
**POS System:** Nozzle-Based with Full Hierarchy  
**Real-Time:** Live preview of meter and stock changes














