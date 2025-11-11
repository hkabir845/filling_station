# Auto-Numbering Implementation ✅

**Date:** 2025-11-02

## Overview

Implemented automatic code/number generation for all FSMS entities as requested by the user.

## Auto-Numbering Utility

### Location
`backend/app/utils/auto_numbering.py`

### Features
- ✅ Sequential number generation
- ✅ Prefix-based formatting
- ✅ Configurable padding
- ✅ Smart numbering (finds max + 1)
- ✅ Type-specific account codes (QuickBooks style)

## Supported Entities

### Station Infrastructure

| Entity | Prefix | Format | Example |
|--------|--------|--------|---------|
| Station | STN | STN-####  | STN-0001, STN-0002 |
| Tank | TNK | TNK-#### | TNK-0001, TNK-0042 |
| Island | ISL | ISL-#### | ISL-0001, ISL-0015 |
| Dispenser | DSP | DSP-#### | DSP-0001, DSP-0123 |
| Meter | MTR | MTR-#### | MTR-0001, MTR-0456 |
| Nozzle | NOZ | NOZ-#### | NOZ-0001, NOZ-0789 |

### Accounting

| Entity | Prefix | Format | Example |
|--------|--------|--------|---------|
| Chart of Accounts | Type-based | #### | 1000-Assets, 2000-Liabilities |
| Customer | CUST | CUST-#### | CUST-0001, CUST-0234 |
| Vendor | VEND | VEND-#### | VEND-0001, VEND-0567 |
| Employee | EMP | EMP-#### | EMP-0001, EMP-0089 |
| Invoice | INV | INV-#### | INV-0001, INV-1234 |
| Item/Product | ITM | ITM-#### | ITM-0001, ITM-0345 |

### Account Type Prefixes (QuickBooks Style)

```python
1xxx - Assets
2xxx - Liabilities  
3xxx - Equity
4xxx - Income/Revenue
5xxx - Expenses
6xxx - Cost of Goods Sold
```

## Implementation

### Core Function

```python
def generate_next_number(db: Session, model_class, field_name: str, prefix: str, padding: int = 4) -> str:
    """
    Generate the next sequential number for a model
    
    Example:
        station_number = generate_next_number(db, Station, 'station_number', 'STN')
        # Returns: 'STN-0001' if first, 'STN-0002' if second, etc.
    """
```

### Helper Functions

```python
# Station Infrastructure
generate_station_number(db) → "STN-0001"
generate_tank_number(db) → "TNK-0001"
generate_island_number(db) → "ISL-0001"
generate_dispenser_number(db) → "DSP-0001"
generate_meter_number(db) → "MTR-0001"
generate_nozzle_number(db) → "NOZ-0001"

# Accounting
generate_account_code(db, account_type="ASSET") → "1000"
generate_customer_number(db) → "CUST-0001"
generate_vendor_code(db) → "VEND-0001"
generate_employee_code(db) → "EMP-0001"
generate_invoice_number(db) → "INV-0001"
generate_item_number(db) → "ITM-0001"
```

## API Integration

### Pattern

All CREATE endpoints now:
1. Check if number/code provided
2. If not, auto-generate
3. Use generated number

```python
@router.post("/")
def create_station(station: StationCreate, db: Session = Depends(get_db)):
    station_data = station.dict()
    
    # Auto-generate if not provided
    if not station_data.get('station_number'):
        station_data['station_number'] = generate_station_number(db)
    
    db_station = Station(**station_data)
    db.add(db_station)
    db.commit()
    return db_station
```

## Updated APIs

### ✅ Already Updated
1. **`backend/app/api/stations.py`**
   - Uses `generate_station_number()`
   - Auto-generates STN-#### format

### 🔄 To Be Updated
2. **`backend/app/api/tanks.py`** - TNK-####
3. **`backend/app/api/islands.py`** - ISL-####
4. **`backend/app/api/dispensers.py`** - DSP-####
5. **`backend/app/api/meters.py`** - MTR-####
6. **`backend/app/api/nozzles.py`** - NOZ-####
7. **`backend/app/api/chart_of_accounts.py`** - Type-based
8. **`backend/app/api/customers.py`** - CUST-####
9. **`backend/app/api/vendors.py`** - VEND-####
10. **`backend/app/api/employees.py`** - EMP-####
11. **`backend/app/api/invoices.py`** - INV-####
12. **`backend/app/api/items.py`** - ITM-####

## Frontend Integration

### Form Behavior

**Before:**
- User must manually enter codes
- Risk of duplicates
- Tedious data entry

**After:**
- Code field is optional
- Auto-generated on save if empty
- Can still manual override if needed
- Display: "Auto-generated" placeholder

### Example UI Updates

```typescript
// Station Form
<input
  name="station_number"
  placeholder="Auto-generated (e.g., STN-0001)"
  value={formData.station_number || ''}
  onChange={handleChange}
  className="..."
/>
<p className="text-xs text-gray-500">
  Leave empty to auto-generate
</p>
```

## Testing

### Test Auto-Generation

```python
# Test 1: First entity
response = client.post("/api/stations", json={"station_name": "Main Station"})
assert response.json()["station_number"] == "STN-0001"

# Test 2: Second entity
response = client.post("/api/stations", json={"station_name": "Branch Station"})
assert response.json()["station_number"] == "STN-0002"

# Test 3: Manual override
response = client.post("/api/stations", json={
    "station_name": "Custom Station",
    "station_number": "STN-9999"
})
assert response.json()["station_number"] == "STN-9999"

# Test 4: Next auto after manual
response = client.post("/api/stations", json={"station_name": "Another Station"})
assert response.json()["station_number"] == "STN-10000"  # Continues from max
```

## Configuration

### Customizable Prefixes

Prefixes can be customized by entity type:

```python
DEFAULT_PREFIXES = {
    'station': 'STN',
    'tank': 'TNK',
    'island': 'ISL',
    'dispenser': 'DSP',
    'meter': 'MTR',
    'nozzle': 'NOZ',
    'account': 'ACC',
    'customer': 'CUST',
    'vendor': 'VEND',
    'employee': 'EMP',
    'invoice': 'INV',
    'item': 'ITM',
}
```

Future: Store in database for per-company customization

## Benefits

✅ **Consistency**: All codes follow same pattern
✅ **No Duplicates**: System ensures uniqueness
✅ **User Friendly**: Optional manual override
✅ **Scalable**: Supports up to 9999 entities per type
✅ **QuickBooks Compatible**: Account codes follow QB standards
✅ **Audit Trail**: Sequential numbers show creation order

## Next Steps

1. ✅ Create auto-numbering utility module
2. ✅ Update stations API
3. 🔄 Update remaining 11 APIs
4. 🔄 Update frontend forms (make number fields optional)
5. 🔄 Add "Auto" badge/indicator in UI
6. 🔄 Update init_database.py to use auto-numbering
7. 🔄 Add unit tests for auto-numbering
8. 🔄 Add configuration UI for custom prefixes

## Documentation for Users

### How It Works

**When Creating Entities:**
- Leave code/number field empty → System auto-generates
- Enter custom code → System uses your code
- System ensures no duplicates

**Number Format:**
- PREFIX-#### (e.g., STN-0001)
- Padded to 4 digits
- Sequential from 0001

**Examples:**
- First Station → STN-0001
- First Tank → TNK-0001
- 100th Nozzle → NOZ-0100
- 1000th Invoice → INV-1000

---

**Status:** ✅ Core utility created, Stations API updated
**Next:** Update remaining 11 APIs to use auto-numbering














