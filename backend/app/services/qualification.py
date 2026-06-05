from sqlalchemy.orm import Session
from app.models import models
from app.services.agent_service import agent_service
from app.schemas import schemas

def qualify_lead(db: Session, lead_id: int):
    db_lead = db.query(models.Lead).filter(models.Lead.id == lead_id).first()
    if not db_lead:
        return None
    
    input_data = {
        "name": db_lead.name,
        "business_name": db_lead.business_name,
        "industry": db_lead.industry,
        "website_url": db_lead.website_url,
        "pain_points": db_lead.pain_points
    }
    
    result = agent_service.run_agent("qualification", input_data)
    
    db_lead.score = result["score"]
    db_lead.status = result["status"]
    db_lead.qualification_summary = result.get("qualification_summary")
    db_lead.recommended_next_action = result.get("recommended_next_action")
    db_lead.recommended_next_action_reason = result.get("recommended_next_action_reason")
    
    db.commit()
    db.refresh(db_lead)
    
    return db_lead
