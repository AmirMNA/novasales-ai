from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.schemas import schemas
from app.services import auth, meeting
from app.core.database import get_db
from app.models import models

router = APIRouter()

@router.get("/", response_model=List[schemas.Meeting])
def read_meetings(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return meeting.get_meetings(db, skip=skip, limit=limit)

@router.post("/book", response_model=schemas.Meeting)
def book_meeting(meeting_in: schemas.MeetingCreate, db: Session = Depends(get_db)):
    return meeting.book_meeting(db, meeting_in=meeting_in)
