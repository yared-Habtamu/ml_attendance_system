from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session
import datetime
from typing import List, Optional

from app.database.connection import get_db
from app.models.session import AttendanceSession
from app.models.course import Course
from app.schemas.session import SessionResponse

router = APIRouter(prefix="/sessions", tags=["sessions"])

@router.post("/", response_model=SessionResponse)
def create_session(
    course_id: int = Form(...),
    duration_minutes: int = Form(60),
    db: Session = Depends(get_db)
):
    """
    Creates an attendance session for a course.
    """
    # Verify course exists
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    # Time calculations (local timezone-naive datetimes for LAN server deployment)
    start_time = datetime.datetime.now()
    end_time = start_time + datetime.timedelta(minutes=duration_minutes)
    session_date = start_time.date()

    # Deactivate / check if another active session for this course is already open
    # For simplicity, we just create the session
    session = AttendanceSession(
        course_id=course_id,
        start_time=start_time,
        end_time=end_time,
        session_date=session_date
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session

@router.get("/", response_model=List[SessionResponse])
def get_sessions(db: Session = Depends(get_db)):
    """
    Lists all sessions.
    """
    return db.query(AttendanceSession).all()

@router.get("/active", response_model=Optional[SessionResponse])
def get_active_session(db: Session = Depends(get_db)):
    """
    Gets the currently active attendance session, if any.
    A session is active if current local time is between start_time and end_time.
    """
    now = datetime.datetime.now()
    active_session = db.query(AttendanceSession).filter(
        AttendanceSession.start_time <= now,
        AttendanceSession.end_time >= now
    ).order_by(AttendanceSession.start_time.desc()).first()
    return active_session

@router.delete("/{session_id}")
def delete_session(session_id: int, db: Session = Depends(get_db)):
    """
    Deletes an attendance session.
    """
    session = db.query(AttendanceSession).filter(AttendanceSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    db.delete(session)
    db.commit()
    return {"message": "Session deleted successfully"}
