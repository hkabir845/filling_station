"""
Fund Transfer API - QuickBooks Style
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from decimal import Decimal

from app.database import get_db
from app.models.fund_transfer import FundTransfer
from app.models.bank_account import BankAccount
from app.models.journal_entry import JournalEntry, JournalEntryLine
from app.models.chart_of_accounts import ChartOfAccount
from app.models.user import User, UserRole
from app.schemas.fund_transfer import FundTransferCreate, FundTransferUpdate, FundTransferResponse
from app.utils.security import check_permission, get_current_active_user
from app.utils.auto_numbering import generate_next_number

router = APIRouter()


def generate_transfer_number(db: Session, company_id: int) -> str:
    """Generate next fund transfer number: FT-0001, FT-0002, etc."""
    return generate_next_number(db, FundTransfer, 'transfer_number', 'FT', 4, company_id)


@router.get("/", response_model=List[FundTransferResponse])
async def get_fund_transfers(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all fund transfers for the company"""
    try:
        company_id = current_user.company_id or 1
        transfers = db.query(FundTransfer).filter(
            FundTransfer.company_id == company_id,
            FundTransfer.is_deleted == False
        ).order_by(FundTransfer.transfer_date.desc()).offset(skip).limit(limit).all()
        
        result = []
        for transfer in transfers:
            from_account = db.query(BankAccount).filter(BankAccount.id == transfer.from_account_id).first()
            to_account = db.query(BankAccount).filter(BankAccount.id == transfer.to_account_id).first()
            
            result.append({
                "id": transfer.id,
                "transfer_number": transfer.transfer_number,
                "transfer_date": transfer.transfer_date.isoformat() if transfer.transfer_date else None,
                "from_account_id": transfer.from_account_id,
                "to_account_id": transfer.to_account_id,
                "amount": float(transfer.amount) if transfer.amount else 0.0,
                "memo": transfer.memo,
                "is_posted": transfer.is_posted,
                "journal_entry_id": transfer.journal_entry_id,
                "created_by": transfer.created_by,
                "created_at": transfer.created_at.isoformat() if transfer.created_at else None,
                "updated_at": transfer.updated_at.isoformat() if transfer.updated_at else None,
                "from_account_name": from_account.account_name if from_account else None,
                "to_account_name": to_account.account_name if to_account else None,
                "from_account_number": from_account.account_number if from_account else None,
                "to_account_number": to_account.account_number if to_account else None
            })
        
        return result
    except Exception as e:
        print(f"Error fetching fund transfers: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching fund transfers: {str(e)}"
        )


@router.get("/{transfer_id}", response_model=FundTransferResponse)
async def get_fund_transfer(
    transfer_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific fund transfer"""
    try:
        company_id = current_user.company_id or 1
        transfer = db.query(FundTransfer).filter(
            FundTransfer.id == transfer_id,
            FundTransfer.company_id == company_id,
            FundTransfer.is_deleted == False
        ).first()
        
        if not transfer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Fund transfer not found"
            )
        
        from_account = db.query(BankAccount).filter(BankAccount.id == transfer.from_account_id).first()
        to_account = db.query(BankAccount).filter(BankAccount.id == transfer.to_account_id).first()
        
        return {
            "id": transfer.id,
            "transfer_number": transfer.transfer_number,
            "transfer_date": transfer.transfer_date.isoformat() if transfer.transfer_date else None,
            "from_account_id": transfer.from_account_id,
            "to_account_id": transfer.to_account_id,
            "amount": float(transfer.amount) if transfer.amount else 0.0,
            "memo": transfer.memo,
            "is_posted": transfer.is_posted,
            "journal_entry_id": transfer.journal_entry_id,
            "created_by": transfer.created_by,
            "created_at": transfer.created_at.isoformat() if transfer.created_at else None,
            "updated_at": transfer.updated_at.isoformat() if transfer.updated_at else None,
            "from_account_name": from_account.account_name if from_account else None,
            "to_account_name": to_account.account_name if to_account else None,
            "from_account_number": from_account.account_number if from_account else None,
            "to_account_number": to_account.account_number if to_account else None
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error fetching fund transfer: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching fund transfer: {str(e)}"
        )


@router.post("/", response_model=FundTransferResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def create_fund_transfer(
    transfer_data: FundTransferCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new fund transfer"""
    try:
        company_id = current_user.company_id or 1
        
        # Validate accounts exist and are different
        if transfer_data.from_account_id == transfer_data.to_account_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="From and To accounts must be different"
            )
        
        from_account = db.query(BankAccount).filter(
            BankAccount.id == transfer_data.from_account_id,
            BankAccount.company_id == company_id
        ).first()
        
        to_account = db.query(BankAccount).filter(
            BankAccount.id == transfer_data.to_account_id,
            BankAccount.company_id == company_id
        ).first()
        
        if not from_account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="From account not found"
            )
        
        if not to_account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="To account not found"
            )
        
        # Validate amount
        if transfer_data.amount <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Transfer amount must be greater than 0"
            )
        
        # Generate transfer number
        transfer_number = generate_transfer_number(db, company_id)
        
        # Create fund transfer
        new_transfer = FundTransfer(
            transfer_number=transfer_number,
            transfer_date=transfer_data.transfer_date,
            from_account_id=transfer_data.from_account_id,
            to_account_id=transfer_data.to_account_id,
            amount=transfer_data.amount,
            memo=transfer_data.memo,
            is_posted=False,
            company_id=company_id,
            created_by=current_user.id
        )
        
        db.add(new_transfer)
        db.commit()
        db.refresh(new_transfer)
        
        # Build response
        return await get_fund_transfer(new_transfer.id, current_user, db)
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error creating fund transfer: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating fund transfer: {str(e)}"
        )


@router.put("/{transfer_id}", response_model=FundTransferResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def update_fund_transfer(
    transfer_id: int,
    transfer_data: FundTransferUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a fund transfer (only if not posted)"""
    try:
        company_id = current_user.company_id or 1
        transfer = db.query(FundTransfer).filter(
            FundTransfer.id == transfer_id,
            FundTransfer.company_id == company_id,
            FundTransfer.is_deleted == False
        ).first()
        
        if not transfer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Fund transfer not found"
            )
        
        # Cannot update posted transfers
        if transfer.is_posted:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot update a posted fund transfer. Unpost it first."
            )
        
        # Validate accounts if provided
        update_data = transfer_data.dict(exclude_unset=True)
        
        from_account_id = update_data.get('from_account_id', transfer.from_account_id)
        to_account_id = update_data.get('to_account_id', transfer.to_account_id)
        
        if from_account_id == to_account_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="From and To accounts must be different"
            )
        
        # Validate accounts exist
        if 'from_account_id' in update_data:
            from_account = db.query(BankAccount).filter(
                BankAccount.id == from_account_id,
                BankAccount.company_id == company_id
            ).first()
            if not from_account:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="From account not found"
                )
        
        if 'to_account_id' in update_data:
            to_account = db.query(BankAccount).filter(
                BankAccount.id == to_account_id,
                BankAccount.company_id == company_id
            ).first()
            if not to_account:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="To account not found"
                )
        
        # Update fields
        for key, value in update_data.items():
            setattr(transfer, key, value)
        
        db.commit()
        db.refresh(transfer)
        
        return await get_fund_transfer(transfer.id, current_user, db)
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error updating fund transfer: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating fund transfer: {str(e)}"
        )


@router.post("/{transfer_id}/post", response_model=FundTransferResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def post_fund_transfer(
    transfer_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Post a fund transfer (create journal entry and update balances)"""
    try:
        company_id = current_user.company_id or 1
        transfer = db.query(FundTransfer).filter(
            FundTransfer.id == transfer_id,
            FundTransfer.company_id == company_id,
            FundTransfer.is_deleted == False
        ).first()
        
        if not transfer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Fund transfer not found"
            )
        
        if transfer.is_posted:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Fund transfer is already posted"
            )
        
        # Get accounts
        from_account = db.query(BankAccount).filter(BankAccount.id == transfer.from_account_id).first()
        to_account = db.query(BankAccount).filter(BankAccount.id == transfer.to_account_id).first()
        
        if not from_account or not to_account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Bank account not found"
            )
        
        # Get chart of accounts for bank accounts
        from_chart_account = None
        to_chart_account = None
        
        if from_account.chart_account_id:
            from_chart_account = db.query(ChartOfAccount).filter(ChartOfAccount.id == from_account.chart_account_id).first()
        
        if to_account.chart_account_id:
            to_chart_account = db.query(ChartOfAccount).filter(ChartOfAccount.id == to_account.chart_account_id).first()
        
        # Create journal entry if accounts are linked to chart of accounts
        journal_entry = None
        if from_chart_account and to_chart_account:
            from app.api.journal_entries import generate_journal_entry_number
            
            entry_number = generate_journal_entry_number(db, company_id)
            journal_entry = JournalEntry(
                entry_number=entry_number,
                entry_date=transfer.transfer_date,
                reference=f"FT-{transfer.transfer_number}",
                description=f"Fund Transfer: {transfer.memo or 'Transfer between bank accounts'}",
                total_debit=transfer.amount,
                total_credit=transfer.amount,
                is_posted=True,  # Auto-post when transfer is posted
                company_id=company_id,
                created_by=current_user.id
            )
            db.add(journal_entry)
            db.flush()
            
            # Create journal entry lines
            # Debit: To Account
            debit_line = JournalEntryLine(
                journal_entry_id=journal_entry.id,
                line_number=1,
                description=f"Transfer from {from_account.account_name}",
                debit_account_id=to_chart_account.id,
                credit_account_id=None,
                amount=transfer.amount
            )
            db.add(debit_line)
            
            # Credit: From Account
            credit_line = JournalEntryLine(
                journal_entry_id=journal_entry.id,
                line_number=2,
                description=f"Transfer to {to_account.account_name}",
                debit_account_id=None,
                credit_account_id=from_chart_account.id,
                amount=transfer.amount
            )
            db.add(credit_line)
            
            # Update chart of account balances
            to_chart_account.current_balance = (to_chart_account.current_balance or Decimal("0.00")) + transfer.amount
            from_chart_account.current_balance = (from_chart_account.current_balance or Decimal("0.00")) - transfer.amount
        
        # Update bank account balances
        from_account.current_balance = (from_account.current_balance or Decimal("0.00")) - transfer.amount
        to_account.current_balance = (to_account.current_balance or Decimal("0.00")) + transfer.amount
        
        # Mark transfer as posted
        transfer.is_posted = True
        if journal_entry:
            transfer.journal_entry_id = journal_entry.id
        
        db.commit()
        db.refresh(transfer)
        
        return await get_fund_transfer(transfer.id, current_user, db)
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error posting fund transfer: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error posting fund transfer: {str(e)}"
        )


@router.post("/{transfer_id}/unpost", response_model=FundTransferResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def unpost_fund_transfer(
    transfer_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Unpost a fund transfer (reverse journal entry and balances)"""
    try:
        company_id = current_user.company_id or 1
        transfer = db.query(FundTransfer).filter(
            FundTransfer.id == transfer_id,
            FundTransfer.company_id == company_id,
            FundTransfer.is_deleted == False
        ).first()
        
        if not transfer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Fund transfer not found"
            )
        
        if not transfer.is_posted:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Fund transfer is not posted"
            )
        
        # Get accounts
        from_account = db.query(BankAccount).filter(BankAccount.id == transfer.from_account_id).first()
        to_account = db.query(BankAccount).filter(BankAccount.id == transfer.to_account_id).first()
        
        if not from_account or not to_account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Bank account not found"
            )
        
        # Reverse bank account balances
        from_account.current_balance = (from_account.current_balance or Decimal("0.00")) + transfer.amount
        to_account.current_balance = (to_account.current_balance or Decimal("0.00")) - transfer.amount
        
        # Reverse journal entry if exists
        if transfer.journal_entry_id:
            journal_entry = db.query(JournalEntry).filter(JournalEntry.id == transfer.journal_entry_id).first()
            if journal_entry:
                # Get lines
                lines = db.query(JournalEntryLine).filter(
                    JournalEntryLine.journal_entry_id == journal_entry.id,
                    JournalEntryLine.is_deleted == False
                ).all()
                
                # Reverse chart of account balances
                for line in lines:
                    if line.debit_account_id:
                        account = db.query(ChartOfAccount).filter(ChartOfAccount.id == line.debit_account_id).first()
                        if account:
                            account.current_balance = (account.current_balance or Decimal("0.00")) - line.amount
                    
                    if line.credit_account_id:
                        account = db.query(ChartOfAccount).filter(ChartOfAccount.id == line.credit_account_id).first()
                        if account:
                            account.current_balance = (account.current_balance or Decimal("0.00")) + line.amount
                
                # Mark journal entry as unposted
                journal_entry.is_posted = False
        
        # Mark transfer as unposted
        transfer.is_posted = False
        
        db.commit()
        db.refresh(transfer)
        
        return await get_fund_transfer(transfer.id, current_user, db)
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error unposting fund transfer: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error unposting fund transfer: {str(e)}"
        )


@router.delete("/{transfer_id}", dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
async def delete_fund_transfer(
    transfer_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a fund transfer (only if not posted)"""
    try:
        company_id = current_user.company_id or 1
        transfer = db.query(FundTransfer).filter(
            FundTransfer.id == transfer_id,
            FundTransfer.company_id == company_id,
            FundTransfer.is_deleted == False
        ).first()
        
        if not transfer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Fund transfer not found"
            )
        
        # Cannot delete posted transfers
        if transfer.is_posted:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete a posted fund transfer. Unpost it first."
            )
        
        # Soft delete
        transfer.is_deleted = True
        db.commit()
        
        return {"message": "Fund transfer deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error deleting fund transfer: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting fund transfer: {str(e)}"
        )

