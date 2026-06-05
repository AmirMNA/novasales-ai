from sqlalchemy.orm import Session
from app.models import models
from app.schemas import schemas
from sqlalchemy import func

def get_stats(db: Session):
    total_leads = db.query(models.Lead).count()
    qualified_leads = db.query(models.Lead).filter(models.Lead.status == "qualified").count()
    booked_calls = db.query(models.Meeting).filter(models.Meeting.status == "confirmed").count()
    
    conversion_rate = (booked_calls / total_leads * 100) if total_leads > 0 else 0
    
    # Simple revenue pipeline estimate: qualified leads * $900 (average package)
    revenue_pipeline = qualified_leads * 900
    
    inbound_count = db.query(models.Lead).filter(models.Lead.source == "inbound").count()
    outbound_count = db.query(models.Lead).filter(models.Lead.source == "outbound").count()
    
    return schemas.DashboardStats(
        total_leads=total_leads,
        qualified_leads=qualified_leads,
        booked_calls=booked_calls,
        conversion_rate=round(conversion_rate, 2),
        revenue_pipeline=float(revenue_pipeline),
        source_breakdown=schemas.SourceBreakdown(
            inbound=inbound_count,
            outbound=outbound_count
        )
    )
