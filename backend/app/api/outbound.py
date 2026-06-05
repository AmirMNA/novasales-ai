from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.schemas import schemas
from app.services import auth, outbound
from app.core.database import get_db
from app.models import models

router = APIRouter()

@router.get("/", response_model=List[schemas.OutboundDraft])
def read_outbound_drafts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return outbound.get_outbound_drafts(db, skip=skip, limit=limit)

@router.post("/", response_model=schemas.OutboundDraft)
def create_outbound_draft(draft_in: schemas.OutboundDraftCreate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    draft = outbound.generate_outbound_draft(
        db, 
        lead_id=draft_in.lead_id, 
        target_business=draft_in.target_business, 
        target_website=draft_in.target_website
    )
    return draft

@router.post("/{id}/approve", response_model=schemas.OutboundDraft)
def approve_outbound_draft(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    draft = outbound.approve_outbound_draft(db, draft_id=id)
    if draft is None:
        raise HTTPException(status_code=404, detail="Draft not found")
    return draft

@router.post("/{id}/reject", response_model=schemas.OutboundDraft)
def reject_outbound_draft(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    draft = outbound.reject_outbound_draft(db, draft_id=id)
    if draft is None:
        raise HTTPException(status_code=404, detail="Draft not found")
    return draft
