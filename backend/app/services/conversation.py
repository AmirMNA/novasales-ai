from sqlalchemy.orm import Session
from app.models import models
from app.schemas import schemas
from app.services.agent_service import agent_service
from datetime import datetime

def add_message(db: Session, lead_id: int, content: str, role: str = "user"):
    db_conv = db.query(models.Conversation).filter(models.Conversation.lead_id == lead_id).first()
    
    if not db_conv:
        db_conv = models.Conversation(lead_id=lead_id, messages=[])
        db.add(db_conv)
        db.commit()
        db.refresh(db_conv)
    
    messages = list(db_conv.messages)
    messages.append({
        "role": role,
        "content": content,
        "timestamp": datetime.utcnow().isoformat()
    })
    
    db_conv.messages = messages
    db.commit()
    db.refresh(db_conv)
    
    if role == "user":
        # Trigger AI response via Orchestrator
        ai_result = agent_service.handle_message(str(lead_id), content)
        
        # Add AI reply to conversation history
        add_message(db, lead_id, ai_result["reply"], role="assistant")
        
        # Update lead data from orchestrator's collected data and score
        db_lead = db.query(models.Lead).filter(models.Lead.id == lead_id).first()
        if db_lead:
            collected = ai_result.get("collected_data", {})
            if "name" in collected: db_lead.name = collected["name"]
            if "business_name" in collected: db_lead.business_name = collected["business_name"]
            if "industry" in collected: db_lead.industry = collected["industry"]
            if "website_url" in collected: db_lead.website_url = collected["website_url"]
            if "email" in collected: db_lead.email = collected["email"]
            if "phone" in collected: db_lead.phone = collected["phone"]
            if "pain_points" in collected:
                pains = collected["pain_points"]
                db_lead.pain_points = ", ".join(pains) if isinstance(pains, list) else str(pains)
            
            if ai_result.get("score"):
                db_lead.score = int(ai_result["score"])
            
            # Map pipeline stage to status if appropriate
            stage = ai_result.get("pipeline_stage")
            if stage == "qualifying":
                db_lead.status = "New"
            elif stage == "recommending" or stage == "sales":
                db_lead.status = "Qualified"
            elif stage == "booking":
                db_lead.status = "Booked"
            elif stage == "complete":
                # Only set to Booked if they actually went through booking
                pass 

            if ai_result.get("recommended_next_action"):
                db_lead.recommended_next_action = ai_result["recommended_next_action"]
            
            db.commit()
            
    return db_conv

def get_conversations(db: Session, lead_id: int):
    return db.query(models.Conversation).filter(models.Conversation.lead_id == lead_id).all()
