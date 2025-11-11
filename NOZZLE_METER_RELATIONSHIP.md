# Nozzle-Meter Relationship: 1-to-1 Architecture

## ✅ Clarified Architecture

### Core Principle:
**1 Nozzle = 1 Meter = 1 Product = 1 Tank**

---

## 🔗 The Relationship Chain

```
┌─────────────────────────────────────────────────────────────────────┐
│                                                                     │
│   NOZZLE        METER         TANK          PRODUCT                │
│   NOZ-0001-A ─→ MTR-0001 ─→ TNK-0001 ─→ Premium Diesel            │
│                                                                     │
│   One nozzle uses one meter to dispense                            │
│   one product from one tank                                        │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 📊 Physical Station Layout

### Example Station with 3 Products:

```
STATION: Adib Filling Station (STN-0001)
│
├── ISLAND 1 (ISL-0001)
│   │
│   ├── DISPENSER 1 (DSP-0001)
│   │   │
│   │   ├── METER 1 (MTR-0001) → Tracks Premium Diesel
│   │   │   └── NOZZLE 1 (NOZ-0001-A) ─→ Dispenses from TANK 1 (Premium Diesel)
│   │   │
│   │   └── METER 2 (MTR-0002) → Tracks Regular Diesel
│   │       └── NOZZLE 2 (NOZ-0002-A) ─→ Dispenses from TANK 2 (Regular Diesel)
│   │
│   └── DISPENSER 2 (DSP-0002)
│       │
│       └── METER 3 (MTR-0003) → Tracks Petrol
│           └── NOZZLE 3 (NOZ-0003-A) ─→ Dispenses from TANK 3 (Petrol)
│
└── ISLAND 2 (ISL-0002)
    │
    └── DISPENSER 3 (DSP-0003)
        │
        ├── METER 4 (MTR-0004) → Tracks Premium Diesel
        │   └── NOZZLE 4 (NOZ-0004-A) ─→ Dispenses from TANK 1 (Premium Diesel)
        │
        └── METER 5 (MTR-0005) → Tracks Regular Diesel
            └── NOZZLE 5 (NOZ-0005-A) ─→ Dispenses from TANK 2 (Regular Diesel)
```

**Key Points**:
1. Each **Meter** has exactly **one Nozzle**
2. Each **Nozzle** dispenses **one Product** from **one Tank**
3. Multiple **Nozzles** can draw from the **same Tank** (e.g., NOZ-0001-A and NOZ-0004-A both from TANK 1)
4. Each **Meter** independently tracks dispensing volume for its nozzle

---

## 🎯 Why This Architecture?

### Regulatory & Operational Benefits:

1. **Accurate Metering**: Each nozzle has its own flow meter for precise measurement
2. **Individual Calibration**: Each meter can be calibrated independently
3. **Audit Trail**: Clear tracking of which meter dispensed what quantity
4. **Maintenance**: Service one meter/nozzle without affecting others
5. **Revenue Tracking**: Know exactly how much fuel each nozzle sold
6. **Compliance**: Meets weights & measures regulations requiring individual metering

---

## 🔢 Numbering System

### Auto-Generated Numbers with 1-to-1 Relationship:

| Meter Number | Nozzle Number | Tank | Product | Relationship |
|--------------|---------------|------|---------|--------------|
| MTR-0001 | NOZ-0001-A | TNK-0001 | Premium Diesel | 1 meter → 1 nozzle → 1 tank |
| MTR-0002 | NOZ-0002-A | TNK-0002 | Regular Diesel | 1 meter → 1 nozzle → 1 tank |
| MTR-0003 | NOZ-0003-A | TNK-0003 | Petrol | 1 meter → 1 nozzle → 1 tank |
| MTR-0004 | NOZ-0004-A | TNK-0001 | Premium Diesel | Different nozzle, same tank |
| MTR-0005 | NOZ-0005-A | TNK-0002 | Regular Diesel | Different nozzle, same tank |

**Pattern**: 
- Nozzle number matches meter sequence: `NOZ-{METER_SEQ}-A`
- Since each meter has only one nozzle, all nozzles end in `-A`
- This clearly shows which nozzle belongs to which meter

---

## 📈 How It Works in Operation

### Scenario: Customer wants Premium Diesel

1. **Customer** drives to Island 1, Dispenser 1
2. **Cashier** selects **Nozzle NOZ-0001-A** (Premium Diesel)
3. System knows:
   - This nozzle uses **Meter MTR-0001**
   - It dispenses from **Tank TNK-0001** (Premium Diesel)
   - Current tank stock: 45,000 liters
   - Current meter reading: 10,235.50 liters
4. **Customer** enters quantity: 50 liters
5. System calculates:
   - **Meter reading AFTER**: 10,235.50 + 50 = **10,285.50 L**
   - **Tank stock AFTER**: 45,000 - 50 = **44,950 L**
6. **Display shows live preview**:
   ```
   Meter MTR-0001:
     Before: 10,235.50 L
     After:  10,285.50 L (+50 L)
   
   Tank TNK-0001:
     Before: 45,000 L
     After:  44,950 L (-50 L)
   ```
7. **Sale completes**, both meter and tank update automatically

---

## 🗄️ Database Relationships

### Current Schema (Supports both 1-to-1 and 1-to-many):

```sql
-- Meter Table
CREATE TABLE meter (
    id INTEGER PRIMARY KEY,
    meter_number VARCHAR(50) NOT NULL,     -- MTR-0001
    meter_name VARCHAR(100) NOT NULL,
    current_reading DECIMAL(15,2),         -- Cumulative reading
    dispenser_id INTEGER REFERENCES dispenser(id),
    company_id INTEGER REFERENCES company(id)
);

-- Nozzle Table
CREATE TABLE nozzle (
    id INTEGER PRIMARY KEY,
    nozzle_number VARCHAR(50) UNIQUE,      -- NOZ-0001-A
    nozzle_name VARCHAR(100) NOT NULL,
    meter_id INTEGER REFERENCES meter(id), -- Links to ONE meter
    tank_id INTEGER REFERENCES tank(id),   -- Links to ONE tank
    company_id INTEGER REFERENCES company(id)
);

-- Tank Table
CREATE TABLE tank (
    id INTEGER PRIMARY KEY,
    tank_number VARCHAR(50) NOT NULL,      -- TNK-0001
    tank_name VARCHAR(100) NOT NULL,
    product_id INTEGER REFERENCES item(id), -- ONE product per tank
    current_stock DECIMAL(15,2),           -- Current stock level
    capacity DECIMAL(15,2),                -- Maximum capacity
    station_id INTEGER REFERENCES station(id),
    company_id INTEGER REFERENCES company(id)
);
```

**Key Constraints**:
- `nozzle.meter_id` → One nozzle links to ONE meter
- `nozzle.tank_id` → One nozzle dispenses from ONE tank
- `tank.product_id` → One tank holds ONE product
- Multiple nozzles CAN link to the same tank (shared tank)

---

## 💡 Real-World Example

### Small Station Setup:

```
Products Available:
  - Premium Diesel (Tank TNK-0001, 50,000 L capacity)
  - Regular Diesel (Tank TNK-0002, 50,000 L capacity)

Physical Setup:
  - 1 Island (ISL-0001)
  - 1 Dispenser (DSP-0001) with 2 sides
  
Side A:
  ├─ Meter MTR-0001 → Nozzle NOZ-0001-A → Premium Diesel (TNK-0001)
  └─ Meter MTR-0002 → Nozzle NOZ-0002-A → Regular Diesel (TNK-0002)

Side B:
  ├─ Meter MTR-0003 → Nozzle NOZ-0003-A → Premium Diesel (TNK-0001)
  └─ Meter MTR-0004 → Nozzle NOZ-0004-A → Regular Diesel (TNK-0002)
```

**Note**: 
- Nozzles NOZ-0001-A and NOZ-0003-A both dispense from **same tank** (TNK-0001)
- Each has its **own meter** (MTR-0001 and MTR-0003)
- System tracks each meter separately for accurate sales reporting

---

## 📊 POS Cashier View

When cashier opens POS, they see nozzle blocks:

```
┌──────────────────────────────────────────┐
│  NOZ-0001-A - Premium Diesel            │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │
│  Meter:  MTR-0001                        │
│  Reading: 10,235.50 L                    │
│                                          │
│  Tank:   TNK-0001 (Premium Diesel)       │
│  Stock:  45,000 / 50,000 L (90%)        │
│  ████████████████░░ 90%                  │
│                                          │
│  Price:  $3.50 / L                       │
└──────────────────────────────────────────┘

┌──────────────────────────────────────────┐
│  NOZ-0002-A - Regular Diesel            │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │
│  Meter:  MTR-0002                        │
│  Reading: 8,452.30 L                     │
│                                          │
│  Tank:   TNK-0002 (Regular Diesel)       │
│  Stock:  38,000 / 50,000 L (76%)        │
│  ███████████████░░░ 76%                  │
│                                          │
│  Price:  $3.20 / L                       │
└──────────────────────────────────────────┘
```

**Each block shows**:
1. Nozzle number and product name
2. **Meter number and current reading** (tracked per nozzle)
3. **Tank number and stock level** (source of fuel)
4. Visual stock indicator
5. Current price

---

## 🔄 Sale Transaction Flow

### Step-by-Step:

1. **Cashier selects nozzle**: NOZ-0001-A
2. **System loads data**:
   ```json
   {
     "nozzle_id": 1,
     "nozzle_number": "NOZ-0001-A",
     "meter_id": 1,
     "meter_number": "MTR-0001",
     "meter_reading": 10235.50,
     "tank_id": 1,
     "tank_number": "TNK-0001",
     "tank_stock": 45000.00,
     "product_id": 1,
     "product_name": "Premium Diesel",
     "unit_price": 3.50
   }
   ```

3. **Cashier enters quantity**: 50 L
4. **System calculates**:
   - Amount: 50 × $3.50 = $175.00
   - New meter reading: 10235.50 + 50 = 10285.50
   - New tank stock: 45000 - 50 = 44950.00

5. **Live preview updates**:
   ```
   BEFORE                   AFTER
   Meter: 10,235.50 L  →   10,285.50 L  (+50 L)
   Tank:  45,000 L     →   44,950 L     (-50 L)
   ```

6. **Sale completes**:
   - Update `meter.current_reading = 10285.50`
   - Update `tank.current_stock = 44950.00`
   - Create `NozzleSale` record
   - Create `Invoice` (if needed)
   - Create journal entries (accounting)

---

## ✅ Benefits of 1-to-1 Architecture

1. **Simplicity**: Clear, direct relationship
2. **Accuracy**: Each meter independently measures its nozzle
3. **Maintenance**: Service one nozzle/meter without affecting others
4. **Compliance**: Meets regulatory requirements for individual metering
5. **Reporting**: Easy to track sales per nozzle/meter
6. **Flexibility**: Multiple nozzles can share tanks (centralized storage)
7. **Scalability**: Add more nozzles/meters as station grows

---

## 🧪 Testing Guide

### Test Case 1: Create Complete Setup

1. **Create Tank**:
   - Name: "Premium Diesel Tank"
   - Capacity: 50,000 L
   - Product: Premium Diesel
   - Result: `TNK-0001`

2. **Create Dispenser**:
   - Name: "Main Dispenser"
   - Island: ISL-0001
   - Result: `DSP-0001`

3. **Create Meter**:
   - Name: "Flow Meter 1"
   - Dispenser: DSP-0001
   - Result: `MTR-0001`

4. **Create Nozzle**:
   - Name: "Premium Diesel Nozzle"
   - Meter: MTR-0001 ← **Links to specific meter**
   - Tank: TNK-0001 ← **Links to specific tank**
   - Result: `NOZ-0001-A` ✅

**Relationship Created**:
```
NOZ-0001-A → MTR-0001 → DSP-0001 → ISL-0001 → STN-0001
     ↓
   TNK-0001 (Premium Diesel)
```

### Test Case 2: Multiple Nozzles, Same Tank

1. Create Meter 2: `MTR-0002`
2. Create Nozzle 2:
   - Meter: MTR-0002
   - Tank: TNK-0001 ← **Same tank as Nozzle 1**
   - Result: `NOZ-0002-A`

**Result**: Both NOZ-0001-A and NOZ-0002-A dispense from TNK-0001, but each has its own meter!

---

## 📚 Summary

| Aspect | Implementation |
|--------|----------------|
| **Relationship** | 1 Nozzle = 1 Meter |
| **Metering** | Each nozzle has dedicated meter |
| **Tracking** | Individual meter readings per nozzle |
| **Tank** | Multiple nozzles can share one tank |
| **Product** | One tank = One product |
| **Numbering** | NOZ-0001-A uses MTR-0001 |
| **Sales** | Tracked per nozzle (and thus per meter) |
| **Stock** | Deducted from linked tank |

---

**✅ System supports perfect 1-to-1 nozzle-meter relationship with flexible tank sharing!**














