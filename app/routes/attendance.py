from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import datetime
import os

from app.database.connection import get_db
from app.models.student import Student
from app.models.face_profile import FaceProfile
from app.models.session import AttendanceSession
from app.models.record import AttendanceRecord
from app.services.face_rec import verify_face
from app.services.attendance import calculate_attendance_status
from app.config import STATIC_DIR

router = APIRouter(prefix="/attendance", tags=["attendance"])
templates = Jinja2Templates(directory="app/templates")

@router.get("/", response_class=HTMLResponse)
def student_attendance_page(request: Request, db: Session = Depends(get_db)):
    """
    Renders the student daily attendance check-in page.
    """
    # Find active session
    now = datetime.datetime.now()
    active_session = db.query(AttendanceSession).filter(
        AttendanceSession.start_time <= now,
        AttendanceSession.end_time >= now
    ).order_by(AttendanceSession.start_time.desc()).first()

    # Get students with registered faces
    registered_student_ids = db.query(FaceProfile.student_id).all()
    registered_student_ids = [r[0] for r in registered_student_ids]
    
    students = db.query(Student).filter(Student.student_id.in_(registered_student_ids)).all()

    return templates.TemplateResponse(
        request=request,
        name="attendance.html",
        context={
            "active_session": active_session,
            "students": students
        }
    )

@router.get("/register", response_class=HTMLResponse)
def student_registration_page(request: Request, db: Session = Depends(get_db)):
    """
    Renders the student Day 1 registration page.
    """
    # Get students who haven't registered their face yet
    registered_subquery = db.query(FaceProfile.student_id).subquery()
    unregistered_students = db.query(Student).filter(Student.student_id.notin_(registered_subquery)).all()

    return templates.TemplateResponse(
        request=request,
        name="registration.html",
        context={
            "students": unregistered_students
        }
    )

@router.post("/submit")
async def submit_attendance(
    student_id: str = Form(...),
    session_id: int = Form(...),
    photo: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Handles attendance check-in submission by verifying identity via facial recognition.
    """
    # 1. Verify session exists and is still open
    session = db.query(AttendanceSession).filter(AttendanceSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Attendance session not found.")
    
    now = datetime.datetime.now()
    if now < session.start_time or now > session.end_time:
        raise HTTPException(status_code=400, detail="This attendance session is closed.")

    # 2. Check if student already checked in
    existing_record = db.query(AttendanceRecord).filter(
        AttendanceRecord.student_id == student_id,
        AttendanceRecord.session_id == session_id
    ).first()
    if existing_record:
        raise HTTPException(status_code=400, detail="You have already marked your attendance for this session.")

    # 3. Load face profile
    profile = db.query(FaceProfile).filter(FaceProfile.student_id == student_id).first()
    if not profile:
        raise HTTPException(status_code=400, detail="Face profile not found. Please register first.")

    # 4. Verify Face Match
    try:
        photo_bytes = await photo.read()
        registered_enc_abs_path = os.path.join(STATIC_DIR, profile.encoding_path)
        
        is_match, distance = verify_face(photo_bytes, registered_enc_abs_path)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

    if not is_match:
        raise HTTPException(
            status_code=400, 
            detail=f"Verification failed. Face does not match registered profile (distance: {distance:.2f})."
        )

    # 5. Record attendance
    status = calculate_attendance_status(session.start_time, now)
    
    try:
        record = AttendanceRecord(
            student_id=student_id,
            session_id=session_id,
            checkin_time=now,
            status=status
        )
        db.add(record)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error saving record: {str(e)}")

    # Confidence score: convert distance to 0-100% (lower distance = higher confidence)
    confidence_pct = round((1.0 - distance) * 100, 1)

    return {
        "status": "success",
        "message": f"Attendance marked successfully! Status: {status}",
        "checkin_time": now.strftime("%H:%M:%S"),
        "attendance_status": status,
        "face_match_confidence": f"{confidence_pct}%",
    }
