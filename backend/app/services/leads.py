from sqlalchemy.orm import Session
from app.models import models
from app.schemas import schemas
from datetime import datetime

def get_leads(db: Session, skip: int = 0, limit: int = 100, status: str = None, score_min: int = None, source: str = None):
    query = db.query(models.Lead)
    if status:
        query = query.filter(models.Lead.status == status)
    if score_min is not None:
        query = query.filter(models.Lead.score >= score_min)
    if source:
        query = query.filter(models.Lead.source == source)
    return query.offset(skip).limit(limit).all()

def get_lead(db: Session, lead_id: int):
    return db.query(models.Lead).filter(models.Lead.id == lead_id).first()

def create_lead(db: Session, lead: schemas.LeadCreate):
    db_lead = models.Lead(**lead.model_dump())
    db.add(db_lead)
    db.commit()
    db.refresh(db_lead)
    return db_lead

def update_lead(db: Session, lead_id: int, lead_update: schemas.LeadUpdate):
    db_lead = get_lead(db, lead_id)
    if not db_lead:
        return None
    
    update_data = lead_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_lead, key, value)
    
    db.commit()
    db.refresh(db_lead)
    return db_lead
