from pydantic import BaseModel, EmailStr, HttpUrl
from typing import Optional, List, Any
from datetime import datetime

# Auth
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None

class UserBase(BaseModel):
    username: str
    email: EmailStr
    role: Optional[str] = "sales_rep"

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Lead
class LeadBase(BaseModel):
    name: str
    business_name: Optional[str] = None
    industry: Optional[str] = None
    website_url: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    pain_points: Optional[str] = None
    source: Optional[str] = "inbound"

class LeadCreate(LeadBase):
    pass

class LeadUpdate(BaseModel):
    name: Optional[str] = None
    business_name: Optional[str] = None
    industry: Optional[str] = None
    website_url: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    pain_points: Optional[str] = None
    score: Optional[int] = None
    status: Optional[str] = None
    qualification_summary: Optional[str] = None
    recommended_next_action: Optional[str] = None
    recommended_next_action_reason: Optional[str] = None

class Lead(LeadBase):
    id: int
    score: int
    status: str
    qualification_summary: Optional[str] = None
    recommended_next_action: Optional[str] = None
    recommended_next_action_reason: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class LeadDetail(Lead):
    conversations: List["Conversation"] = []

# Conversation
class Message(BaseModel):
    role: str
    content: str
    timestamp: datetime

class ConversationBase(BaseModel):
    lead_id: int
    messages: List[dict]

class ConversationCreate(ConversationBase):
    pass

class Conversation(ConversationBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Meeting
class MeetingBase(BaseModel):
    lead_id: int
    preferred_time: Optional[datetime] = None
    booked_time: Optional[datetime] = None

class MeetingCreate(MeetingBase):
    pass

class Meeting(MeetingBase):
    id: int
    status: str
    confirmation_sent: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Outbound
class OutboundDraftBase(BaseModel):
    lead_id: Optional[int] = None
    target_business: str
    target_website: Optional[str] = None
    analysis_summary: Optional[str] = None
    draft_content: str

class OutboundDraftCreate(OutboundDraftBase):
    pass

class OutboundDraft(OutboundDraftBase):
    id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

# Dashboard
class SourceBreakdown(BaseModel):
    inbound: int
    outbound: int

class DashboardStats(BaseModel):
    total_leads: int
    qualified_leads: int
    booked_calls: int
    conversion_rate: float
    revenue_pipeline: float
    source_breakdown: SourceBreakdown
