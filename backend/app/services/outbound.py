from sqlalchemy.orm import Session
from app.models import models
from app.schemas import schemas
from app.services.agent_service import agent_service

def generate_outbound_draft(db: Session, lead_id: int = None, target_business: str = None, target_website: str = None):
    input_data = {
        "target_business": target_business,
        "target_website": target_website
    }
    
    if lead_id:
        db_lead = db.query(models.Lead).filter(models.Lead.id == lead_id).first()
        if db_lead:
            input_data["target_business"] = db_lead.business_name
            input_data["target_website"] = db_lead.website_url

    result = agent_service.run_agent("outbound_assistant", input_data)
    
    db_draft = models.OutboundDraft(
        lead_id=lead_id,
        target_business=input_data["target_business"],
        target_website=input_data["target_website"],
        analysis_summary=result.get("analysis_summary", ""),
        draft_content=result["content"],
        status="pending"
    )
    db.add(db_draft)
    db.commit()
    db.refresh(db_draft)
    return db_draft

def approve_outbound_draft(db: Session, draft_id: int):
    db_draft = db.query(models.OutboundDraft).filter(models.OutboundDraft.id == draft_id).first()
    if not db_draft:
        return None
    
    db_draft.status = "approved"
    db.commit()
    db.refresh(db_draft)
    return db_draft

def reject_outbound_draft(db: Session, draft_id: int):
    db_draft = db.query(models.OutboundDraft).filter(models.OutboundDraft.id == draft_id).first()
    if not db_draft:
        return None
    
    db_draft.status = "rejected"
    db.commit()
    db.refresh(db_draft)
    return db_draft

def get_outbound_drafts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.OutboundDraft).offset(skip).limit(limit).all()
