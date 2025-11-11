"""
Payment Management API (QuickBooks Style)
Handles Payment Received (AR), Payment Made (AP), and Deposits
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, or_, and_
from typing import List, Optional
from decimal import Decimal
from datetime import date, datetime, timedelta

from app.database import get_db
from app.models.payment import Payment, PaymentType, PaymentMethod, PaymentAllocation, Deposit, DepositStatus
from app.models.invoice import Invoice, InvoiceStatus
from app.models.bill import Bill, BillStatus
from app.models.customer import Customer
from app.models.vendor import Vendor
from app.models.bank_account import BankAccount
from app.models.chart_of_accounts import ChartOfAccount, AccountType, AccountSubType
from app.models.journal_entry import JournalEntry, JournalEntryLine
from app.utils.auto_numbering import generate_payment_number, generate_deposit_number
from app.models.user import User, UserRole
from app.schemas.payment import (
    CustomerPaymentCreate, CustomerPaymentResponse,
    VendorPaymentCreate, VendorPaymentResponse,
    DepositCreate, DepositResponse,
    OutstandingInvoice, OutstandingBill,
    UndepositedFundsSummary,
    PaymentAllocationResponse
)
from app.utils.security import check_permission, get_current_active_user, get_current_user

router = APIRouter()


# ============================================================================
# PAYMENT RECEIVED (Accounts Receivable)
# ============================================================================

@router.get("/received/outstanding", response_model=List[OutstandingInvoice], dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
def get_outstanding_invoices(
    customer_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all outstanding invoices (invoices with balance_due > 0)
    """
    company_id = current_user.company_id or 1
    
    query = db.query(Invoice).filter(
        Invoice.company_id == company_id,
        Invoice.balance_due > 0,
        Invoice.status != InvoiceStatus.VOID
    )
    
    if customer_id:
        query = query.filter(Invoice.customer_id == customer_id)
    
    invoices = query.order_by(Invoice.invoice_date.asc()).all()
    
    result = []
    today = date.today()
    for invoice in invoices:
        days_overdue = None
        if invoice.due_date and invoice.due_date < today:
            days_overdue = (today - invoice.due_date).days
        
        result.append(OutstandingInvoice(
            id=invoice.id,
            invoice_number=invoice.invoice_number,
            invoice_date=invoice.invoice_date,
            due_date=invoice.due_date,
            customer_id=invoice.customer_id,
            customer_name=invoice.customer.display_name if invoice.customer else "",
            total_amount=invoice.total_amount,
            amount_paid=invoice.amount_paid,
            balance_due=invoice.balance_due,
            days_overdue=days_overdue
        ))
    
    return result


@router.post("/received", response_model=CustomerPaymentResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.CASHIER]))])
def create_customer_payment(
    payment_data: CustomerPaymentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create customer payment (Payment Received)
    - Payment goes to Undeposited Funds
    - Allocates payment to invoices (full or partial)
    - Updates invoice amounts and customer balance
    - Creates journal entries
    """
    company_id = current_user.company_id or 1
    
    # Validate customer
    customer = db.query(Customer).filter(
        Customer.id == payment_data.customer_id,
        Customer.company_id == company_id
    ).first()
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Validate allocations
    if not payment_data.allocations or len(payment_data.allocations) == 0:
        raise HTTPException(status_code=400, detail="At least one invoice allocation is required")
    
    # Validate total allocation matches payment amount
    total_allocated = sum(alloc.allocated_amount for alloc in payment_data.allocations)
    if abs(total_allocated - payment_data.amount) > Decimal("0.01"):  # Allow small rounding difference
        raise HTTPException(status_code=400, detail=f"Total allocation ({total_allocated}) must equal payment amount ({payment_data.amount})")
    
    # Validate invoices and allocations
    invoice_ids = [alloc.invoice_id for alloc in payment_data.allocations if alloc.invoice_id]
    invoices = db.query(Invoice).filter(
        Invoice.id.in_(invoice_ids),
        Invoice.company_id == company_id,
        Invoice.customer_id == payment_data.customer_id
    ).all()
    
    if len(invoices) != len(invoice_ids):
        raise HTTPException(status_code=400, detail="One or more invoices not found or do not belong to this customer")
    
    # Check that allocations don't exceed invoice balances
    invoice_dict = {inv.id: inv for inv in invoices}
    for alloc in payment_data.allocations:
        if alloc.invoice_id:
            invoice = invoice_dict[alloc.invoice_id]
            if alloc.allocated_amount > invoice.balance_due:
                raise HTTPException(
                    status_code=400,
                    detail=f"Allocation amount ({alloc.allocated_amount}) exceeds invoice balance ({invoice.balance_due}) for invoice {invoice.invoice_number}"
                )
    
    try:
        # Generate payment number
        payment_number = generate_payment_number(db, company_id)
        
        # Create payment
        payment = Payment(
            payment_number=payment_number,
            payment_date=payment_data.payment_date,
            payment_method=PaymentMethod(payment_data.payment_method),
            payment_type=PaymentType.CUSTOMER_PAYMENT,
            amount=payment_data.amount,
            reference_number=payment_data.reference_number,
            customer_id=payment_data.customer_id,
            deposit_status=DepositStatus.UNDEPOSITED,
            memo=payment_data.memo,
            company_id=company_id
        )
        
        db.add(payment)
        db.flush()
        
        # Create allocations and update invoices
        for alloc_data in payment_data.allocations:
            if alloc_data.invoice_id:
                invoice = invoice_dict[alloc_data.invoice_id]
                
                # Create allocation
                allocation = PaymentAllocation(
                    payment_id=payment.id,
                    invoice_id=alloc_data.invoice_id,
                    allocated_amount=alloc_data.allocated_amount,
                    discount_amount=alloc_data.discount_amount,
                    company_id=company_id
                )
                db.add(allocation)
                
                # Update invoice
                invoice.amount_paid += alloc_data.allocated_amount
                invoice.balance_due -= alloc_data.allocated_amount
                
                # Update invoice status
                if invoice.balance_due <= Decimal("0.01"):  # Consider paid if balance is negligible
                    invoice.status = InvoiceStatus.PAID
                    invoice.balance_due = Decimal("0.00")
                elif invoice.amount_paid > Decimal("0.00"):
                    invoice.status = InvoiceStatus.PARTIALLY_PAID
        
        # Update customer balance (reduce AR)
        customer.current_balance -= payment_data.amount
        
        # Get or create Undeposited Funds account
        undeposited_funds_account = db.query(ChartOfAccount).filter(
            ChartOfAccount.company_id == company_id,
            ChartOfAccount.account_sub_type == AccountSubType.UNDEPOSITED_FUNDS
        ).first()
        
        if not undeposited_funds_account:
            # Create Undeposited Funds account if it doesn't exist
            from app.utils.auto_numbering import generate_account_code
            undeposited_funds_account = ChartOfAccount(
                account_code="1205",  # Standard account code for Undeposited Funds
                account_name="Undeposited Funds",
                account_type=AccountType.ASSET,
                account_sub_type=AccountSubType.UNDEPOSITED_FUNDS,
                current_balance=Decimal("0.00"),
                company_id=company_id,
                is_system_account=True
            )
            db.add(undeposited_funds_account)
            db.flush()
        
        # Get Accounts Receivable account
        ar_account = db.query(ChartOfAccount).filter(
            ChartOfAccount.company_id == company_id,
            ChartOfAccount.account_sub_type == AccountSubType.ACCOUNTS_RECEIVABLE
        ).first()
        
        if not ar_account:
            raise HTTPException(status_code=500, detail="Accounts Receivable account not found. Please set up Chart of Accounts.")
        
        # Create journal entry: Debit Undeposited Funds, Credit Accounts Receivable
        journal_entry = JournalEntry(
            entry_number=f"JE-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            entry_date=payment_data.payment_date,
            description=f"Customer Payment: {payment_number}",
            reference=payment_number,
            total_debit=payment_data.amount,
            total_credit=payment_data.amount,
            is_posted=True,
            company_id=company_id,
            created_by=current_user.id
        )
        db.add(journal_entry)
        db.flush()
        
        # Debit Undeposited Funds
        db.add(JournalEntryLine(
            journal_entry_id=journal_entry.id,
            line_number=1,
            debit_account_id=undeposited_funds_account.id,
            credit_account_id=None,
            amount=payment_data.amount,
            description=f"Payment received from {customer.display_name}"
        ))
        
        # Credit Accounts Receivable
        db.add(JournalEntryLine(
            journal_entry_id=journal_entry.id,
            line_number=2,
            debit_account_id=None,
            credit_account_id=ar_account.id,
            amount=payment_data.amount,
            description=f"Payment applied to invoices"
        ))
        
        # Update account balances
        undeposited_funds_account.current_balance += payment_data.amount
        ar_account.current_balance -= payment_data.amount
        
        db.commit()
        db.refresh(payment)
        
        # Get allocations for response
        allocations = db.query(PaymentAllocation).filter(
            PaymentAllocation.payment_id == payment.id
        ).all()
        
        return CustomerPaymentResponse(
            id=payment.id,
            payment_number=payment.payment_number,
            payment_date=payment.payment_date,
            payment_method=payment.payment_method.value,
            payment_type=payment.payment_type.value,
            amount=payment.amount,
            reference_number=payment.reference_number,
            customer_id=payment.customer_id,
            deposit_status=payment.deposit_status.value,
            deposit_id=payment.deposit_id,
            memo=payment.memo,
            allocations=[PaymentAllocationResponse(
                id=alloc.id,
                payment_id=alloc.payment_id,
                invoice_id=alloc.invoice_id,
                bill_id=alloc.bill_id,
                allocated_amount=alloc.allocated_amount,
                discount_amount=alloc.discount_amount
            ) for alloc in allocations],
            created_at=payment.created_at,
            updated_at=payment.updated_at
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating payment: {str(e)}")


# ============================================================================
# PAYMENT MADE (Accounts Payable)
# ============================================================================

@router.get("/made/outstanding", response_model=List[OutstandingBill], dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def get_outstanding_bills(
    vendor_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all outstanding bills (bills with balance_due > 0)
    """
    company_id = current_user.company_id or 1
    
    query = db.query(Bill).filter(
        Bill.company_id == company_id,
        Bill.balance_due > 0,
        Bill.status != BillStatus.VOID
    )
    
    if vendor_id:
        query = query.filter(Bill.vendor_id == vendor_id)
    
    bills = query.order_by(Bill.bill_date.asc()).all()
    
    result = []
    today = date.today()
    for bill in bills:
        days_overdue = None
        if bill.due_date and bill.due_date < today:
            days_overdue = (today - bill.due_date).days
        
        result.append(OutstandingBill(
            id=bill.id,
            bill_number=bill.bill_number,
            bill_date=bill.bill_date,
            due_date=bill.due_date,
            vendor_id=bill.vendor_id,
            vendor_name=bill.vendor.vendor_name if bill.vendor else "",
            total_amount=bill.total_amount,
            amount_paid=bill.amount_paid,
            balance_due=bill.balance_due,
            days_overdue=days_overdue
        ))
    
    return result


@router.post("/made", response_model=VendorPaymentResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def create_vendor_payment(
    payment_data: VendorPaymentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create vendor payment (Payment Made)
    - Payment comes from bank account
    - Allocates payment to bills (full or partial)
    - Updates bill amounts and vendor balance
    - Reduces bank account balance
    - Creates journal entries
    """
    company_id = current_user.company_id or 1
    
    # Validate vendor
    vendor = db.query(Vendor).filter(
        Vendor.id == payment_data.vendor_id,
        Vendor.company_id == company_id
    ).first()
    
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    
    # Validate bank account
    bank_account = db.query(BankAccount).filter(
        BankAccount.id == payment_data.bank_account_id,
        BankAccount.company_id == company_id
    ).first()
    
    if not bank_account:
        raise HTTPException(status_code=404, detail="Bank account not found")
    
    # Check sufficient balance
    if bank_account.current_balance < payment_data.amount:
        raise HTTPException(status_code=400, detail="Insufficient bank account balance")
    
    # Validate allocations
    if not payment_data.allocations or len(payment_data.allocations) == 0:
        raise HTTPException(status_code=400, detail="At least one bill allocation is required")
    
    # Validate total allocation matches payment amount
    total_allocated = sum(alloc.allocated_amount for alloc in payment_data.allocations)
    if abs(total_allocated - payment_data.amount) > Decimal("0.01"):
        raise HTTPException(status_code=400, detail=f"Total allocation ({total_allocated}) must equal payment amount ({payment_data.amount})")
    
    # Validate bills and allocations
    bill_ids = [alloc.bill_id for alloc in payment_data.allocations if alloc.bill_id]
    bills = db.query(Bill).filter(
        Bill.id.in_(bill_ids),
        Bill.company_id == company_id,
        Bill.vendor_id == payment_data.vendor_id
    ).all()
    
    if len(bills) != len(bill_ids):
        raise HTTPException(status_code=400, detail="One or more bills not found or do not belong to this vendor")
    
    # Check that allocations don't exceed bill balances
    bill_dict = {bill.id: bill for bill in bills}
    for alloc in payment_data.allocations:
        if alloc.bill_id:
            bill = bill_dict[alloc.bill_id]
            if alloc.allocated_amount > bill.balance_due:
                raise HTTPException(
                    status_code=400,
                    detail=f"Allocation amount ({alloc.allocated_amount}) exceeds bill balance ({bill.balance_due}) for bill {bill.bill_number}"
                )
    
    try:
        # Generate payment number
        payment_number = generate_payment_number(db, company_id)
        
        # Create payment
        payment = Payment(
            payment_number=payment_number,
            payment_date=payment_data.payment_date,
            payment_method=PaymentMethod(payment_data.payment_method),
            payment_type=PaymentType.VENDOR_PAYMENT,
            amount=payment_data.amount,
            reference_number=payment_data.reference_number,
            vendor_id=payment_data.vendor_id,
            bank_account_id=payment_data.bank_account_id,
            memo=payment_data.memo,
            company_id=company_id
        )
        
        db.add(payment)
        db.flush()
        
        # Create allocations and update bills
        for alloc_data in payment_data.allocations:
            if alloc_data.bill_id:
                bill = bill_dict[alloc_data.bill_id]
                
                # Create allocation
                allocation = PaymentAllocation(
                    payment_id=payment.id,
                    bill_id=alloc_data.bill_id,
                    allocated_amount=alloc_data.allocated_amount,
                    discount_amount=alloc_data.discount_amount,
                    company_id=company_id
                )
                db.add(allocation)
                
                # Update bill
                bill.amount_paid += alloc_data.allocated_amount
                bill.balance_due -= alloc_data.allocated_amount
                
                # Update bill status
                if bill.balance_due <= Decimal("0.01"):
                    bill.status = BillStatus.PAID
                    bill.balance_due = Decimal("0.00")
                elif bill.amount_paid > Decimal("0.00"):
                    bill.status = BillStatus.PARTIALLY_PAID
        
        # Update vendor balance (reduce AP)
        vendor.current_balance -= payment_data.amount
        
        # Update bank account balance (reduce)
        bank_account.current_balance -= payment_data.amount
        
        # Get Accounts Payable account
        ap_account = db.query(ChartOfAccount).filter(
            ChartOfAccount.company_id == company_id,
            ChartOfAccount.account_sub_type == AccountSubType.ACCOUNTS_PAYABLE
        ).first()
        
        if not ap_account:
            raise HTTPException(status_code=500, detail="Accounts Payable account not found. Please set up Chart of Accounts.")
        
        # Get bank account's chart account
        bank_chart_account = bank_account.chart_account
        if not bank_chart_account:
            raise HTTPException(status_code=500, detail="Bank account is not linked to a Chart of Accounts account.")
        
        # Create journal entry: Debit Accounts Payable, Credit Bank Account
        journal_entry = JournalEntry(
            entry_number=f"JE-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            entry_date=payment_data.payment_date,
            description=f"Vendor Payment: {payment_number}",
            reference=payment_number,
            total_debit=payment_data.amount,
            total_credit=payment_data.amount,
            is_posted=True,
            company_id=company_id,
            created_by=current_user.id
        )
        db.add(journal_entry)
        db.flush()
        
        # Debit Accounts Payable
        db.add(JournalEntryLine(
            journal_entry_id=journal_entry.id,
            line_number=1,
            debit_account_id=ap_account.id,
            credit_account_id=None,
            amount=payment_data.amount,
            description=f"Payment to {vendor.vendor_name}"
        ))
        
        # Credit Bank Account
        db.add(JournalEntryLine(
            journal_entry_id=journal_entry.id,
            line_number=2,
            debit_account_id=None,
            credit_account_id=bank_chart_account.id,
            amount=payment_data.amount,
            description=f"Payment from {bank_account.account_name}"
        ))
        
        # Update account balances
        ap_account.current_balance -= payment_data.amount
        bank_chart_account.current_balance -= payment_data.amount
        
        db.commit()
        db.refresh(payment)
        
        # Get allocations for response
        allocations = db.query(PaymentAllocation).filter(
            PaymentAllocation.payment_id == payment.id
        ).all()
        
        return VendorPaymentResponse(
            id=payment.id,
            payment_number=payment.payment_number,
            payment_date=payment.payment_date,
            payment_method=payment.payment_method.value,
            payment_type=payment.payment_type.value,
            amount=payment.amount,
            reference_number=payment.reference_number,
            vendor_id=payment.vendor_id,
            bank_account_id=payment.bank_account_id,
            memo=payment.memo,
            allocations=[PaymentAllocationResponse(
                id=alloc.id,
                payment_id=alloc.payment_id,
                invoice_id=alloc.invoice_id,
                bill_id=alloc.bill_id,
                allocated_amount=alloc.allocated_amount,
                discount_amount=alloc.discount_amount
            ) for alloc in allocations],
            created_at=payment.created_at,
            updated_at=payment.updated_at
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating payment: {str(e)}")


# ============================================================================
# DEPOSITS (Undeposited Funds Management)
# ============================================================================

@router.get("/undeposited-funds", response_model=UndepositedFundsSummary, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def get_undeposited_funds(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all undeposited customer payments
    """
    company_id = current_user.company_id or 1
    
    payments = db.query(Payment).filter(
        Payment.company_id == company_id,
        Payment.payment_type == PaymentType.CUSTOMER_PAYMENT,
        Payment.deposit_status == DepositStatus.UNDEPOSITED
    ).order_by(Payment.payment_date.asc()).all()
    
    total_amount = sum(payment.amount for payment in payments)
    
    payment_responses = []
    for payment in payments:
        allocations = db.query(PaymentAllocation).filter(
            PaymentAllocation.payment_id == payment.id
        ).all()
        
        payment_responses.append(CustomerPaymentResponse(
            id=payment.id,
            payment_number=payment.payment_number,
            payment_date=payment.payment_date,
            payment_method=payment.payment_method.value,
            payment_type=payment.payment_type.value,
            amount=payment.amount,
            reference_number=payment.reference_number,
            customer_id=payment.customer_id,
            deposit_status=payment.deposit_status.value,
            deposit_id=payment.deposit_id,
            memo=payment.memo,
            allocations=[PaymentAllocationResponse(
                id=alloc.id,
                payment_id=alloc.payment_id,
                invoice_id=alloc.invoice_id,
                bill_id=alloc.bill_id,
                allocated_amount=alloc.allocated_amount,
                discount_amount=alloc.discount_amount
            ) for alloc in allocations],
            created_at=payment.created_at,
            updated_at=payment.updated_at
        ))
    
    return UndepositedFundsSummary(
        total_amount=total_amount,
        payment_count=len(payments),
        payments=payment_responses
    )


@router.post("/deposits", response_model=DepositResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def create_deposit(
    deposit_data: DepositCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create deposit - transfer payments from Undeposited Funds to bank account
    """
    company_id = current_user.company_id or 1
    
    # Validate bank account
    bank_account = db.query(BankAccount).filter(
        BankAccount.id == deposit_data.bank_account_id,
        BankAccount.company_id == company_id
    ).first()
    
    if not bank_account:
        raise HTTPException(status_code=404, detail="Bank account not found")
    
    # Validate payments
    if not deposit_data.payment_ids or len(deposit_data.payment_ids) == 0:
        raise HTTPException(status_code=400, detail="At least one payment is required")
    
    payments = db.query(Payment).filter(
        Payment.id.in_(deposit_data.payment_ids),
        Payment.company_id == company_id,
        Payment.payment_type == PaymentType.CUSTOMER_PAYMENT,
        Payment.deposit_status == DepositStatus.UNDEPOSITED
    ).all()
    
    if len(payments) != len(deposit_data.payment_ids):
        raise HTTPException(status_code=400, detail="One or more payments not found or already deposited")
    
    total_amount = sum(payment.amount for payment in payments)
    
    try:
        # Generate deposit number
        deposit_number = generate_deposit_number(db, company_id)
        
        # Create deposit
        deposit = Deposit(
            deposit_number=deposit_number,
            deposit_date=deposit_data.deposit_date,
            total_amount=total_amount,
            bank_account_id=deposit_data.bank_account_id,
            memo=deposit_data.memo,
            company_id=company_id
        )
        
        db.add(deposit)
        db.flush()
        
        # Update payments
        for payment in payments:
            payment.deposit_status = DepositStatus.DEPOSITED
            payment.deposit_id = deposit.id
        
        # Update bank account balance (increase)
        bank_account.current_balance += total_amount
        
        # Get Undeposited Funds account
        undeposited_funds_account = db.query(ChartOfAccount).filter(
            ChartOfAccount.company_id == company_id,
            ChartOfAccount.account_sub_type == AccountSubType.UNDEPOSITED_FUNDS
        ).first()
        
        if not undeposited_funds_account:
            raise HTTPException(status_code=500, detail="Undeposited Funds account not found")
        
        # Get bank account's chart account
        bank_chart_account = bank_account.chart_account
        if not bank_chart_account:
            raise HTTPException(status_code=500, detail="Bank account is not linked to a Chart of Accounts account.")
        
        # Create journal entry: Debit Bank Account, Credit Undeposited Funds
        journal_entry = JournalEntry(
            entry_number=f"JE-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            entry_date=deposit_data.deposit_date,
            description=f"Deposit: {deposit_number}",
            reference=deposit_number,
            total_debit=total_amount,
            total_credit=total_amount,
            is_posted=True,
            company_id=company_id,
            created_by=current_user.id
        )
        db.add(journal_entry)
        db.flush()
        
        # Debit Bank Account
        db.add(JournalEntryLine(
            journal_entry_id=journal_entry.id,
            line_number=1,
            debit_account_id=bank_chart_account.id,
            credit_account_id=None,
            amount=total_amount,
            description=f"Deposit to {bank_account.account_name}"
        ))
        
        # Credit Undeposited Funds
        db.add(JournalEntryLine(
            journal_entry_id=journal_entry.id,
            line_number=2,
            debit_account_id=None,
            credit_account_id=undeposited_funds_account.id,
            amount=total_amount,
            description=f"Deposit from Undeposited Funds"
        ))
        
        # Update account balances
        bank_chart_account.current_balance += total_amount
        undeposited_funds_account.current_balance -= total_amount
        
        db.commit()
        db.refresh(deposit)
        
        return DepositResponse(
            id=deposit.id,
            deposit_number=deposit.deposit_number,
            deposit_date=deposit.deposit_date,
            total_amount=deposit.total_amount,
            bank_account_id=deposit.bank_account_id,
            is_reconciled=deposit.is_reconciled,
            reconciled_date=deposit.reconciled_date,
            memo=deposit.memo,
            payment_count=len(payments),
            created_at=deposit.created_at,
            updated_at=deposit.updated_at
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating deposit: {str(e)}")


@router.get("/deposits", response_model=List[DepositResponse], dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def get_deposits(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all deposits
    """
    company_id = current_user.company_id or 1
    
    deposits = db.query(Deposit).filter(
        Deposit.company_id == company_id
    ).order_by(Deposit.deposit_date.desc()).offset(skip).limit(limit).all()
    
    result = []
    for deposit in deposits:
        payment_count = db.query(func.count(Payment.id)).filter(
            Payment.deposit_id == deposit.id
        ).scalar() or 0
        
        result.append(DepositResponse(
            id=deposit.id,
            deposit_number=deposit.deposit_number,
            deposit_date=deposit.deposit_date,
            total_amount=deposit.total_amount,
            bank_account_id=deposit.bank_account_id,
            is_reconciled=deposit.is_reconciled,
            reconciled_date=deposit.reconciled_date,
            memo=deposit.memo,
            payment_count=payment_count,
            created_at=deposit.created_at,
            updated_at=deposit.updated_at
        ))
    
    return result


# ============================================================================
# LEGACY ENDPOINTS (for backward compatibility)
# ============================================================================

@router.get("/", response_model=List[dict], dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def get_payments(
    skip: int = 0,
    limit: int = 100,
    payment_type: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all payments (both received and made)"""
    company_id = current_user.company_id or 1
    
    query = db.query(Payment).filter(Payment.company_id == company_id)
    
    if payment_type:
        query = query.filter(Payment.payment_type == PaymentType(payment_type))
    
    payments = query.order_by(Payment.payment_date.desc()).offset(skip).limit(limit).all()
    
    result = []
    for payment in payments:
        allocations = db.query(PaymentAllocation).filter(
            PaymentAllocation.payment_id == payment.id
        ).all()
        
        payment_dict = {
            "id": payment.id,
            "payment_number": payment.payment_number,
            "payment_date": payment.payment_date,
            "payment_method": payment.payment_method.value,
            "payment_type": payment.payment_type.value,
            "amount": float(payment.amount),
            "reference_number": payment.reference_number,
            "memo": payment.memo,
            "customer_id": payment.customer_id,
            "vendor_id": payment.vendor_id,
            "bank_account_id": payment.bank_account_id,
            "deposit_status": payment.deposit_status.value if payment.deposit_status else None,
            "created_at": payment.created_at,
            "updated_at": payment.updated_at,
            "allocations": [
                {
                    "id": alloc.id,
                    "invoice_id": alloc.invoice_id,
                    "bill_id": alloc.bill_id,
                    "allocated_amount": float(alloc.allocated_amount),
                    "discount_amount": float(alloc.discount_amount)
                }
                for alloc in allocations
            ]
        }
        
        # Add customer/vendor names
        if payment.customer_id:
            customer = db.query(Customer).filter(Customer.id == payment.customer_id).first()
            payment_dict["customer_name"] = customer.display_name if customer else None
        
        if payment.vendor_id:
            vendor = db.query(Vendor).filter(Vendor.id == payment.vendor_id).first()
            payment_dict["vendor_name"] = vendor.vendor_name if vendor else None
        
        result.append(payment_dict)
    
    return result
