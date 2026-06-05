"""
NovaSales AI — Database Migration Script
Moves from SQLite to PostgreSQL (Neon) for production.

Usage:
    python scripts/migrate_to_postgres.py
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker

def migrate():
    # Connect to SQLite (old)
    sqlite_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "novasales.db")
    if not os.path.exists(sqlite_path):
        print("No SQLite database found. Skipping migration.")
        return

    pg_url = os.getenv("DATABASE_URL")
    if not pg_url:
        print("DATABASE_URL not set. Set it to your Neon PostgreSQL connection string.")
        sys.exit(1)

    print(f"Migrating from SQLite to PostgreSQL...")
    print(f"Source: {sqlite_path}")
    print(f"Target: {pg_url[:50]}...")

    # Load SQLite data
    sqlite_engine = create_engine(f"sqlite:///{sqlite_path}")
    sqlite_meta = MetaData()
    sqlite_meta.reflect(bind=sqlite_engine)
    
    # Create PostgreSQL tables
    pg_engine = create_engine(pg_url)
    
    from app.models.models import Base
    Base.metadata.create_all(bind=pg_engine)
    
    SessionSQLite = sessionmaker(bind=sqlite_engine)
    SessionPG = sessionmaker(bind=pg_engine)
    
    sqlite_session = SessionSQLite()
    pg_session = SessionPG()
    
    try:
        # Migrate users
        users = sqlite_session.execute("SELECT * FROM users").fetchall()
        for user in users:
            pg_session.execute(
                "INSERT INTO users (id, email, hashed_password, username, role, is_active) VALUES (:id, :email, :hashed_password, :username, :role, :is_active)",
                {"id": user.id, "email": user.email, "hashed_password": user.hashed_password, 
                 "username": user.username, "role": user.role, "is_active": user.is_active}
            )
        
        # Migrate leads
        leads = sqlite_session.execute("SELECT * FROM leads").fetchall()
        for lead in leads:
            pg_session.execute(
                "INSERT INTO leads (id, name, business_name, industry, website_url, email, phone, pain_points, score, status, source, qualification_summary, recommended_next_action, recommended_next_action_reason, created_at, updated_at) VALUES (:id, :name, :business_name, :industry, :website_url, :email, :phone, :pain_points, :score, :status, :source, :qualification_summary, :recommended_next_action, :recommended_next_action_reason, :created_at, :updated_at)",
                {"id": lead.id, "name": lead.name, "business_name": lead.business_name, 
                 "industry": lead.industry, "website_url": lead.website_url, "email": lead.email,
                 "phone": lead.phone, "pain_points": lead.pain_points, "score": lead.score,
                 "status": lead.status, "source": lead.source}
            )
        
        pg_session.commit()
        print(f"Migration complete! Migrated {len(users)} users and {len(leads)} leads.")
    except Exception as e:
        pg_session.rollback()
        print(f"Migration error: {e}")
        raise
    finally:
        sqlite_session.close()
        pg_session.close()

if __name__ == "__main__":
    migrate()