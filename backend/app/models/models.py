from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    role = Column(String, default="sales_rep") # admin, sales_rep
    created_at = Column(DateTime, server_default=func.now())

class Lead(Base):
    __tablename__ = "leads"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    business_name = Column(String)
    industry = Column(String)
    website_url = Column(String)
    email = Column(String)
    phone = Column(String)
    pain_points = Column(Text)
    score = Column(Integer, default=0) # 1-10
    status = Column(String, default="New") # New, Qualified, Booked, Closed, Lost
    source = Column(String) # inbound, outbound
    qualification_summary = Column(Text)
    recommended_next_action = Column(Text)
    recommended_next_action_reason = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    
    conversations = relationship("Conversation", back_populates="lead")
    meetings = relationship("Meeting", back_populates="lead")
    outbound_drafts = relationship("OutboundDraft", back_populates="lead")

class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"))
    messages = Column(JSON) # List of {role, content, timestamp}
    created_at = Column(DateTime, server_default=func.now())
    
    lead = relationship("Lead", back_populates="conversations")

class Meeting(Base):
    __tablename__ = "meetings"
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"))
    preferred_time = Column(DateTime)
    booked_time = Column(DateTime)
    status = Column(String, default="pending") # pending, confirmed, cancelled
    confirmation_sent = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    
    lead = relationship("Lead", back_populates="meetings")

class OutboundDraft(Base):
    __tablename__ = "outbound_drafts"
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True)
    target_business = Column(String)
    target_website = Column(String)
    analysis_summary = Column(Text)
    draft_content = Column(Text)
    status = Column(String, default="pending") # pending, approved, rejected
    created_at = Column(DateTime, server_default=func.now())
    
    lead = relationship("Lead", back_populates="outbound_drafts")
