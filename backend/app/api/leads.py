from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.schemas import schemas
from app.services import auth, leads, qualification, conversation
from app.core.database import get_db
from app.models import models

router = APIRouter()

@router.get("/", response_model=List[schemas.Lead])
def read_leads(
    skip: int = 0, 
    limit: int = 100, 
    status: Optional[str] = None,
    score_min: Optional[int] = None,
    source: Optional[str] = None,
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(auth.get_current_user)
):
    return leads.get_leads(db, skip=skip, limit=limit, status=status, score_min=score_min, source=source)

@router.post("/", response_model=schemas.Lead)
def create_lead(lead: schemas.LeadCreate, db: Session = Depends(get_db)):
    return leads.create_lead(db=db, lead=lead)

@router.get("/{id}", response_model=schemas.LeadDetail)
def read_lead(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    db_lead = leads.get_lead(db, lead_id=id)
    if db_lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    return db_lead

@router.put("/{id}", response_model=schemas.Lead)
def update_lead(id: int, lead_update: schemas.LeadUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    db_lead = leads.update_lead(db, lead_id=id, lead_update=lead_update)
    if db_lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    return db_lead

@router.post("/{id}/qualify", response_model=schemas.Lead)
def qualify_lead(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    db_lead = qualification.qualify_lead(db, lead_id=id)
    if db_lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    return db_lead

@router.post("/{id}/conversation")
def chat_with_lead(id: int, message: schemas.Message, db: Session = Depends(get_db)):
    return conversation.add_message(db, lead_id=id, content=message.content, role=message.role)

@router.get("/{id}/conversations")
def read_conversations(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return conversation.get_conversations(db, lead_id=id)
