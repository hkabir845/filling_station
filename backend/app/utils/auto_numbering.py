"""
Auto-Numbering Utility for generating sequential codes
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, select


def generate_next_number(db: Session, model_class, field_name: str, prefix: str, padding: int = 4, company_id: int = None) -> str:
    """
    Generate the next sequential number for a model
    
    Args:
        db: Database session
        model_class: SQLAlchemy model class
        field_name: Name of the field containing the number (e.g., 'station_number')
        prefix: Prefix for the number (e.g., 'STN', 'TNK', 'NOZ')
        padding: Number of digits for padding (default: 4)
    
    Returns:
        Formatted number string (e.g., 'STN-0001', 'TNK-0042')
    
    Example:
        station_number = generate_next_number(db, Station, 'station_number', 'STN')
        # Returns: 'STN-0001' if first, 'STN-0002' if second, etc.
    """
    # Get the field attribute from the model
    field = getattr(model_class, field_name)
    
    # Build query filter
    query = db.query(field).filter(field.like(f"{prefix}-%"))
    
    # Filter by company if company_id is provided and model has company_id
    if company_id and hasattr(model_class, 'company_id'):
        company_id_field = getattr(model_class, 'company_id')
        query = query.filter(company_id_field == company_id)
    
    existing_numbers = query.all()
    
    if not existing_numbers:
        # First number
        next_num = 1
    else:
        # Extract numeric parts and find the maximum
        max_num = 0
        for (number,) in existing_numbers:
            try:
                # Extract number after prefix and dash (e.g., "STN-0042" -> 42)
                numeric_part = number.split('-')[-1]
                num = int(numeric_part)
                if num > max_num:
                    max_num = num
            except (ValueError, IndexError):
                continue
        
        next_num = max_num + 1
    
    # Format with padding
    formatted_number = f"{prefix}-{str(next_num).zfill(padding)}"
    
    return formatted_number


def generate_station_number(db: Session, company_id: int = None) -> str:
    """Generate next station number: STN-0001, STN-0002, etc."""
    from app.models.station import Station
    return generate_next_number(db, Station, 'station_number', 'STN')


def generate_tank_number(db: Session, station_id: int = None) -> str:
    """Generate next tank number: TNK-0001, TNK-0002, etc."""
    from app.models.tank import Tank
    return generate_next_number(db, Tank, 'tank_number', 'TNK')


def generate_island_number(db: Session, station_id: int = None) -> str:
    """Generate next island number: ISL-0001, ISL-0002, etc."""
    from app.models.island import Island
    return generate_next_number(db, Island, 'island_number', 'ISL')


def generate_dispenser_number(db: Session, island_id: int = None) -> str:
    """Generate next dispenser number: DSP-0001, DSP-0002, etc."""
    from app.models.dispenser import Dispenser
    return generate_next_number(db, Dispenser, 'dispenser_number', 'DSP')


def generate_meter_number(db: Session, dispenser_id: int = None) -> str:
    """Generate next meter number: MTR-0001, MTR-0002, etc."""
    from app.models.meter import Meter
    return generate_next_number(db, Meter, 'meter_number', 'MTR')


def generate_nozzle_number(db: Session, meter_id: int = None) -> str:
    """
    Generate nozzle number synced with meter.
    If meter_id provided: NOZ-{METER_SEQ}-{LETTER}
    e.g., Meter MTR-0001 → Nozzles NOZ-0001-A, NOZ-0001-B, NOZ-0001-C
    Otherwise: NOZ-0001, NOZ-0002, etc.
    """
    from app.models.nozzle import Nozzle
    from app.models.meter import Meter
    
    if meter_id:
        # Get the meter
        meter = db.query(Meter).filter(Meter.id == meter_id).first()
        if meter and meter.meter_number:
            # Extract meter sequence (e.g., MTR-0001 → 0001)
            try:
                meter_seq = meter.meter_number.split('-')[-1]
                
                # Count existing nozzles for this meter
                nozzle_count = db.query(Nozzle).filter(
                    Nozzle.meter_id == meter_id
                ).count()
                
                # Generate letter suffix (A, B, C, D...)
                suffix = chr(65 + nozzle_count)  # 65 = 'A' in ASCII
                
                return f"NOZ-{meter_seq}-{suffix}"
            except (IndexError, ValueError):
                pass
    
    # Fallback to sequential numbering
    return generate_next_number(db, Nozzle, 'nozzle_number', 'NOZ')


def generate_account_code(db: Session, account_type: str = None) -> str:
    """
    Generate next account code: ACC-1000, ACC-1001, etc.
    Or type-specific: 1000-Assets, 2000-Liabilities, 3000-Equity, 4000-Income, 5000-Expenses
    """
    from app.models.chart_of_accounts import ChartOfAccounts
    
    # Type-specific prefixes (QuickBooks style)
    type_prefixes = {
        'ASSET': '1',
        'LIABILITY': '2',
        'EQUITY': '3',
        'INCOME': '4',
        'EXPENSE': '5',
        'COST_OF_GOODS_SOLD': '6'
    }
    
    if account_type and account_type in type_prefixes:
        prefix = type_prefixes[account_type]
        # Find highest number starting with this prefix
        existing = db.query(ChartOfAccounts.account_code).filter(
            ChartOfAccounts.account_code.like(f"{prefix}%")
        ).all()
        
        if not existing:
            # First account of this type
            return f"{prefix}000"
        
        max_num = 0
        for (code,) in existing:
            try:
                num = int(code)
                if num > max_num:
                    max_num = num
            except ValueError:
                continue
        
        next_num = max_num + 1
        # Ensure it starts with the right prefix
        if not str(next_num).startswith(prefix):
            next_num = int(prefix + "001")
        
        return str(next_num)
    
    # Generic account code
    return generate_next_number(db, ChartOfAccounts, 'account_code', 'ACC')


def generate_customer_number(db: Session) -> str:
    """Generate next customer number: CUST-0001, CUST-0002, etc."""
    from app.models.customer import Customer
    return generate_next_number(db, Customer, 'customer_number', 'CUST')


def generate_vendor_code(db: Session) -> str:
    """Generate next vendor code: VEND-0001, VEND-0002, etc."""
    from app.models.vendor import Vendor
    return generate_next_number(db, Vendor, 'vendor_code', 'VEND')


def generate_employee_code(db: Session) -> str:
    """Generate next employee code: EMP-0001, EMP-0002, etc."""
    from app.models.employee import Employee
    return generate_next_number(db, Employee, 'employee_code', 'EMP')


def generate_invoice_number(db: Session) -> str:
    """Generate next invoice number: INV-0001, INV-0002, etc."""
    from app.models.invoice import Invoice
    return generate_next_number(db, Invoice, 'invoice_number', 'INV')


def generate_item_number(db: Session) -> str:
    """Generate next item/product number: ITM-0001, ITM-0002, etc."""
    from app.models.item import Item
    return generate_next_number(db, Item, 'item_number', 'ITM')


def generate_bill_number(db: Session, company_id: int = None) -> str:
    """Generate next bill number: BILL-0001, BILL-0002, etc."""
    from app.models.bill import Bill
    return generate_next_number(db, Bill, 'bill_number', 'BILL')


def generate_payment_number(db: Session, company_id: int = None) -> str:
    """Generate next payment number: PAY-0001, PAY-0002, etc."""
    from app.models.payment import Payment
    return generate_next_number(db, Payment, 'payment_number', 'PAY', company_id=company_id)


def generate_deposit_number(db: Session, company_id: int = None) -> str:
    """Generate next deposit number: DEP-0001, DEP-0002, etc."""
    from app.models.payment import Deposit
    return generate_next_number(db, Deposit, 'deposit_number', 'DEP', company_id=company_id)


# Configurable prefixes (can be stored in database or config)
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
    'bill': 'BILL',
    'payment': 'PAY',
}


def get_prefix(entity_type: str) -> str:
    """Get the prefix for a given entity type"""
    return DEFAULT_PREFIXES.get(entity_type.lower(), 'GEN')

