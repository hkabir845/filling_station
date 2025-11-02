"""
Journal Entry API - Double-Entry Bookkeeping
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.journal_entry import JournalEntry, JournalEntryLine
from app.models.user import UserRole
from app.schemas.journal_entry import JournalEntryCreate, JournalEntryUpdate, JournalEntryResponse
from app.utils.security import check_permission, get_current_user

router = APIRouter()

@router.get("/", response_model=List[JournalEntryResponse])
def get_journal_entries(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    entries = db.query(JournalEntry).offset(skip).limit(limit).all()
    return entries

@router.get("/{entry_id}", response_model=JournalEntryResponse)
def get_journal_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.query(JournalEntry).filter(JournalEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    return entry

@router.post("/", response_model=JournalEntryResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def create_journal_entry(entry: JournalEntryCreate, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    entry_data = entry.dict(exclude={'lines'})
    entry_data['company_id'] = 1
    entry_data['created_by'] = current_user.id
    db_entry = JournalEntry(**entry_data)
    db.add(db_entry)
    db.flush()
    
    # Add lines
    for line in entry.lines:
        line_data = line.dict()
        line_data['journal_entry_id'] = db_entry.id
        db_line = JournalEntryLine(**line_data)
        db.add(db_line)
    
    db.commit()
    db.refresh(db_entry)
    return db_entry

@router.put("/{entry_id}", response_model=JournalEntryResponse, dependencies=[Depends(check_permission([UserRole.ADMIN, UserRole.ACCOUNTANT]))])
def update_journal_entry(entry_id: int, entry: JournalEntryUpdate, db: Session = Depends(get_db)):
    db_entry = db.query(JournalEntry).filter(JournalEntry.id == entry_id).first()
    if not db_entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    if db_entry.is_posted:
        raise HTTPException(status_code=400, detail="Cannot modify posted journal entry")
    
    for key, value in entry.dict(exclude_unset=True).items():
        setattr(db_entry, key, value)
    
    db.commit()
    db.refresh(db_entry)
    return db_entry

@router.delete("/{entry_id}", dependencies=[Depends(check_permission([UserRole.ADMIN]))])
def delete_journal_entry(entry_id: int, db: Session = Depends(get_db)):
    db_entry = db.query(JournalEntry).filter(JournalEntry.id == entry_id).first()
    if not db_entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    if db_entry.is_posted:
        raise HTTPException(status_code=400, detail="Cannot delete posted journal entry")
    
    db.delete(db_entry)
    db.commit()
    return {"message": "Journal entry deleted"}



