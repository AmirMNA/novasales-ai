import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.core.database import SessionLocal, engine
from app.models import models
from app.services import auth
from app.schemas import schemas

def init_db():
    models.Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    # Check if admin exists
    admin = auth.get_user_by_email(db, "admin@novasales.ai")
    if not admin:
        auth.create_user(db, schemas.UserCreate(
            username="admin",
            email="admin@novasales.ai",
            password="admin123",
            role="admin"
        ))
        print("Created admin user: admin@novasales.ai")
    db.close()

if __name__ == "__main__":
    init_db()
