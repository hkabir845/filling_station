"""
Journal Entry API - Double-Entry Bookkeeping
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from decimal import Decimal

from app.database import get_db
from app.models.journal_entry import JournalEntry, JournalEntryLine
from app.models.user import User, UserRole
from app.models.chart_of_accounts import ChartOfAccount
from app.schemas.journal_entry import JournalEntryCreate, JournalEntryUpdate, JournalEntryResponse, JournalLineCreate
from app.utils.security import check_permission, get_current_active_user
from app.utils.auto_numbering import generate_next_number

router = APIRouter()


def generate_journal_entry_number(db: Session, company_id: int) -> str:
    """Generate next journal entry number: JE-0001, JE-0002, etc."""
    return generate_next_number(db, JournalEntry, 'entry_number', 'JE', 4, company_id)


@router.get("/", response_model=List[JournalEntryResponse])
async def get_journal_entries(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all journal entries for the company"""
    try:
        # Handle case where user might not have company_id
        company_id = current_user.company_id or 1
        entries = db.query(JournalEntry).filter(
            JournalEntry.company_id == company_id,
            JournalEntry.is_deleted == False
        ).order_by(JournalEntry.entry_date.desc()).offset(skip).limit(limit).all()
        
        # Build response with account names
        result = []
        for entry in entries:
            # Access entry fields directly without triggering relationships
            lines_data = []
            # Query lines explicitly to avoid relationship issues
            lines = db.query(JournalEntryLine).filter(
                JournalEntryLine.journal_entry_id == entry.id,
                JournalEntryLine.is_deleted == False
            ).order_by(JournalEntryLine.line_number).all()
            
            for line in lines:
                debit_account = None
                credit_account = None
                if line.debit_account_id:
                    debit_account = db.query(ChartOfAccount).filter(ChartOfAccount.id == line.debit_account_id).first()
                if line.credit_account_id:
                    credit_account = db.query(ChartOfAccount).filter(ChartOfAccount.id == line.credit_account_id).first()
                
                # Convert Decimal to float for JSON serialization
                lines_data.append({
                    "id": line.id,
                    "journal_entry_id": line.journal_entry_id,
                    "line_number": line.line_number,
                    "description": line.description,
                    "debit_account_id": line.debit_account_id,
                    "credit_account_id": line.credit_account_id,
                    "amount": float(line.amount) if line.amount else 0.0,
                    "debit_account_name": debit_account.account_name if debit_account else None,
                    "credit_account_name": credit_account.account_name if credit_account else None,
                    "debit_account_code": debit_account.account_code if debit_account else None,
                    "credit_account_code": credit_account.account_code if credit_account else None
                })
            
            # Convert dates and decimals to JSON-serializable formats
            result.append({
                "id": entry.id,
                "entry_number": entry.entry_number,
                "entry_date": entry.entry_date.isoformat() if entry.entry_date else None,
                "reference": entry.reference,
                "description": entry.description,
                "total_debit": float(entry.total_debit) if entry.total_debit else 0.0,
                "total_credit": float(entry.total_credit) if entry.total_credit else 0.0,
                "is_posted": entry.is_posted,
                "created_by": entry.created_by,
                "created_at": entry.created_at.isoformat() if entry.created_at else None,
                "updated_at": entry.updated_at.isoformat() if entry.updated_at else None,
                "lines": lines_data
            })
        
        return result
    except Exception as e:
        print(f"Error fetching journal entries: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching journal entries: {str(e)}"
        )


@router.get("/{entry_id}", response_model=JournalEntryResponse)
async def get_journal_entry(
    entry_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific journal entry"""
    # Handle case where user might not have company_id
    company_id = current_user.company_id or 1
    entry = db.query(JournalEntry).filter(
        JournalEntry.id == entry_id,
        JournalEntry.company_id == company_id,
        JournalEntry.is_deleted == False
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Journal entry not found"
        )
    
    # Build response with account names - query lines explicitly to avoid relationship issues
    lines_data = []
    lines = db.query(JournalEntryLine).filter(
        JournalEntryLine.journal_entry_id == entry.id,
        JournalEntryLine.is_deleted == False
    ).order_by(JournalEntryLine.line_number).all()
    
    for line in lines:
        debit_account = None
        credit_account = None
        if line.debit_account_id:
            debit_account = db.query(ChartOfAccount).filter(ChartOfAccount.id == line.debit_account_id).first()
        if line.credit_account_id:
            credit_account = db.query(ChartOfAccount).filter(ChartOfAccount.id == line.credit_account_id).first()
        
        lines_data.append({
            "id": line.id,
            "journal_entry_id": line.journal_entry_id,
            "line_number": line.line_number,
            "description": line.description,
            "debit_account_id": line.debit_account_id,
            "credit_account_id": line.credit_account_id,
            "amount": float(line.amount) if line.amount else 0.0,
            "debit_account_name": debit_account.account_name if debit_account else None,
            "credit_account_name": credit_account.account_name if credit_account else None,
            "debit_account_code": debit_account.account_code if debit_account else None,
            "credit_account_code": credit_account.account_code if credit_account else None
        })
    
    # Convert dates and decimals to JSON-serializable formats
    return {
        "id": entry.id,
        "entry_number": entry.entry_number,
        "entry_date": entry.entry_date.isoformat() if entry.entry_date else None,
        "reference": entry.reference,
        "description": entry.description,
        "total_debit": float(entry.total_debit) if entry.total_debit else 0.0,
        "total_credit": float(entry.total_credit) if entry.total_credit else 0.0,
        "is_posted": entry.is_posted,
        "created_by": entry.created_by,
        "created_at": entry.created_at.isoformat() if entry.created_at else None,
        "updated_at": entry.updated_at.isoformat() if entry.updated_at else None,
        "lines": lines_data
    }


@router.post("/", response_model=JournalEntryResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def create_journal_entry(
    entry_data: JournalEntryCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new journal entry"""
    try:
        # Handle case where user might not have company_id
        company_id = current_user.company_id or 1
        
        # Calculate totals
        total_debit = sum(line.amount for line in entry_data.lines if line.debit_account_id is not None)
        total_credit = sum(line.amount for line in entry_data.lines if line.credit_account_id is not None)
        
        # Validate balance (already validated in schema, but double-check)
        if total_debit != total_credit:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Journal entry must be balanced. Debit: {total_debit}, Credit: {total_credit}"
            )
        
        # Generate entry number
        entry_number = generate_journal_entry_number(db, company_id)
        
        # Create journal entry
        new_entry = JournalEntry(
            entry_number=entry_number,
            entry_date=entry_data.entry_date,
            reference=entry_data.reference,
            description=entry_data.description,
            total_debit=total_debit,
            total_credit=total_credit,
            is_posted=False,
            company_id=company_id,
            created_by=current_user.id
        )
        
        db.add(new_entry)
        db.flush()
        
        # Add lines
        for idx, line_data in enumerate(entry_data.lines, start=1):
            # Validate that line has either debit or credit, not both
            if line_data.debit_account_id and line_data.credit_account_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Line {idx}: Cannot have both debit and credit accounts"
                )
            if not line_data.debit_account_id and not line_data.credit_account_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Line {idx}: Must have either debit or credit account"
                )
            
            line = JournalEntryLine(
                journal_entry_id=new_entry.id,
                line_number=idx,
                description=line_data.description,
                debit_account_id=line_data.debit_account_id,
                credit_account_id=line_data.credit_account_id,
                amount=line_data.amount
            )
            db.add(line)
        
        db.commit()
        db.refresh(new_entry)
        
        # Build response
        return await get_journal_entry(new_entry.id, current_user, db)
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error creating journal entry: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating journal entry: {str(e)}"
        )


@router.put("/{entry_id}", response_model=JournalEntryResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def update_journal_entry(
    entry_id: int,
    entry_data: JournalEntryUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a journal entry"""
    # Handle case where user might not have company_id
    company_id = current_user.company_id or 1
    entry = db.query(JournalEntry).filter(
        JournalEntry.id == entry_id,
        JournalEntry.company_id == company_id,
        JournalEntry.is_deleted == False
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Journal entry not found"
        )
    
    if entry.is_posted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot modify posted journal entry"
        )
    
    # Update entry fields
    update_data = entry_data.dict(exclude_unset=True, exclude={'lines'})
    for field, value in update_data.items():
        setattr(entry, field, value)
    
    # Update lines if provided
    if entry_data.lines is not None:
        # Delete existing lines
        db.query(JournalEntryLine).filter(JournalEntryLine.journal_entry_id == entry.id).delete()
        
        # Calculate totals
        total_debit = sum(line.amount for line in entry_data.lines if line.debit_account_id is not None)
        total_credit = sum(line.amount for line in entry_data.lines if line.credit_account_id is not None)
        
        if total_debit != total_credit:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Journal entry must be balanced. Debit: {total_debit}, Credit: {total_credit}"
            )
        
        entry.total_debit = total_debit
        entry.total_credit = total_credit
        
        # Add new lines
        for idx, line_data in enumerate(entry_data.lines, start=1):
            if line_data.debit_account_id and line_data.credit_account_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Line {idx}: Cannot have both debit and credit accounts"
                )
            if not line_data.debit_account_id and not line_data.credit_account_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Line {idx}: Must have either debit or credit account"
                )
            
            line = JournalEntryLine(
                journal_entry_id=entry.id,
                line_number=idx,
                description=line_data.description,
                debit_account_id=line_data.debit_account_id,
                credit_account_id=line_data.credit_account_id,
                amount=line_data.amount
            )
            db.add(line)
    
    db.commit()
    db.refresh(entry)
    
    # Build response
    return await get_journal_entry(entry.id, current_user, db)


@router.post("/{entry_id}/post", response_model=JournalEntryResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def post_journal_entry(
    entry_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Post a journal entry (update account balances)"""
    # Handle case where user might not have company_id
    company_id = current_user.company_id or 1
    entry = db.query(JournalEntry).filter(
        JournalEntry.id == entry_id,
        JournalEntry.company_id == company_id,
        JournalEntry.is_deleted == False
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Journal entry not found"
        )
    
    if entry.is_posted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Journal entry is already posted"
        )
    
    # Query lines explicitly to avoid relationship loading issues
    lines = db.query(JournalEntryLine).filter(
        JournalEntryLine.journal_entry_id == entry.id,
        JournalEntryLine.is_deleted == False
    ).all()
    
    # Update account balances
    for line in lines:
        if line.debit_account_id:
            account = db.query(ChartOfAccount).filter(ChartOfAccount.id == line.debit_account_id).first()
            if account:
                account.current_balance = (account.current_balance or Decimal("0.00")) + line.amount
        
        if line.credit_account_id:
            account = db.query(ChartOfAccount).filter(ChartOfAccount.id == line.credit_account_id).first()
            if account:
                account.current_balance = (account.current_balance or Decimal("0.00")) - line.amount
    
    entry.is_posted = True
    db.commit()
    db.refresh(entry)
    
    return await get_journal_entry(entry.id, current_user, db)


@router.post("/{entry_id}/unpost", response_model=JournalEntryResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def unpost_journal_entry(
    entry_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Unpost a journal entry (reverse account balances)"""
    # Handle case where user might not have company_id
    company_id = current_user.company_id or 1
    entry = db.query(JournalEntry).filter(
        JournalEntry.id == entry_id,
        JournalEntry.company_id == company_id,
        JournalEntry.is_deleted == False
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Journal entry not found"
        )
    
    if not entry.is_posted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Journal entry is not posted"
        )
    
    # Query lines explicitly to avoid relationship loading issues
    lines = db.query(JournalEntryLine).filter(
        JournalEntryLine.journal_entry_id == entry.id,
        JournalEntryLine.is_deleted == False
    ).all()
    
    # Reverse account balances
    for line in lines:
        if line.debit_account_id:
            account = db.query(ChartOfAccount).filter(ChartOfAccount.id == line.debit_account_id).first()
            if account:
                account.current_balance = (account.current_balance or Decimal("0.00")) - line.amount
        
        if line.credit_account_id:
            account = db.query(ChartOfAccount).filter(ChartOfAccount.id == line.credit_account_id).first()
            if account:
                account.current_balance = (account.current_balance or Decimal("0.00")) + line.amount
    
    entry.is_posted = False
    db.commit()
    db.refresh(entry)
    
    return await get_journal_entry(entry.id, current_user, db)


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(check_permission([UserRole.ADMIN]))])
async def delete_journal_entry(
    entry_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a journal entry (soft delete)"""
    # Handle case where user might not have company_id
    company_id = current_user.company_id or 1
    entry = db.query(JournalEntry).filter(
        JournalEntry.id == entry_id,
        JournalEntry.company_id == company_id
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Journal entry not found"
        )
    
    if entry.is_posted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete posted journal entry. Unpost it first."
        )
    
    # Soft delete
    entry.is_deleted = True
    
    db.commit()
    
    return None
