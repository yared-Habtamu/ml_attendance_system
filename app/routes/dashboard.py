from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import datetime

from app.database.connection import get_db
from app.models.student import Student
from app.models.face_profile import FaceProfile
from app.models.course import Course
from app.models.session import AttendanceSession
from app.models.record import AttendanceRecord
from app.utils.network import get_lan_ip

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/", response_class=HTMLResponse)
def get_dashboard(request: Request, db: Session = Depends(get_db)):
    # Get active LAN IP
    lan_ip = get_lan_ip()
    server_url = f"http://{lan_ip}:8000"

    # Today's date
    today = datetime.date.today()

    # Calculations for stats
    total_students = db.query(Student).count()
    
    # Get today's sessions
    today_sessions = db.query(AttendanceSession).filter(AttendanceSession.session_date == today).all()
    session_ids = [s.id for s in today_sessions]

    # Attendance records for today's sessions
    if session_ids:
        today_records = db.query(AttendanceRecord).filter(AttendanceRecord.session_id.in_(session_ids)).all()
    else:
        today_records = []

    present_count = sum(1 for r in today_records if r.status == "Present")
    late_count = sum(1 for r in today_records if r.status == "Late")
    
    # Absent count is (total registered students who haven't checked in) + (explicit absent records)
    # Actually, we should count all students who haven't checked in for today's session as Absent.
    # Let's calculate: for each session today, how many students are in the database, and how many are checked in.
    # For MVP simplicity, we display count of Present, Late, and we can query explicitly marked Absent records.
    absent_count = sum(1 for r in today_records if r.status == "Absent")
    
    # Courses list for creating session
    courses = db.query(Course).all()

    # Student list with registration status
    students = db.query(Student).all()
    registered_student_ids = {fp.student_id for fp in db.query(FaceProfile.student_id).all()}
    
    student_list = []
    for s in students:
        student_list.append({
            "id": s.id,
            "student_id": s.student_id,
            "full_name": s.full_name,
            "department": s.department,
            "section": s.section,
            "has_face": s.student_id in registered_student_ids
        })

    # Recent active sessions details
    active_sessions = db.query(AttendanceSession).order_by(AttendanceSession.start_time.desc()).limit(5).all()
    
    sessions_list = []
    now = datetime.datetime.utcnow() # we store times in UTC or local, let's be consistent.
    # In SQLite, we can store timezone-naive datetimes representing local time.
    # The laptop is run locally, so local time is fine!
    now_local = datetime.datetime.now()

    for s in active_sessions:
        is_active = s.start_time <= now_local <= s.end_time
        sessions_list.append({
            "id": s.id,
            "course_code": s.course.course_code,
            "course_name": s.course.course_name,
            "start_time": s.start_time.strftime("%H:%M"),
            "end_time": s.end_time.strftime("%H:%M"),
            "date": s.session_date.strftime("%Y-%m-%d"),
            "is_active": is_active
        })

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "server_url": server_url,
            "total_students": total_students,
            "present_count": present_count,
            "late_count": late_count,
            "absent_count": absent_count,
            "courses": courses,
            "students": student_list,
            "sessions": sessions_list,
        }
    )
