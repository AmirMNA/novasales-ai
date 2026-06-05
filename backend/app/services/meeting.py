from sqlalchemy.orm import Session
from app.models import models
from app.schemas import schemas
from datetime import datetime

def book_meeting(db: Session, meeting_in: schemas.MeetingCreate):
    db_meeting = models.Meeting(
        lead_id=meeting_in.lead_id,
        preferred_time=meeting_in.preferred_time,
        booked_time=meeting_in.booked_time,
        status="confirmed",
        confirmation_sent=True
    )
    db.add(db_meeting)
    
    # Update lead status
    db_lead = db.query(models.Lead).filter(models.Lead.id == meeting_in.lead_id).first()
    if db_lead:
        db_lead.status = "Booked"
        
    db.commit()
    db.refresh(db_meeting)
    return db_meeting

def get_meetings(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Meeting).offset(skip).limit(limit).all()
