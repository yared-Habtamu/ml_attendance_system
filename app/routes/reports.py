from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import csv
import io
import datetime

from app.database.connection import get_db
from app.models.student import Student
from app.models.session import AttendanceSession
from app.models.record import AttendanceRecord
from app.models.course import Course
from app.models.face_profile import FaceProfile

router = APIRouter(prefix="/reports", tags=["reports"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
def view_reports(request: Request, db: Session = Depends(get_db)):
    """
    Renders the reporting dashboard.
    """
    sessions = db.query(AttendanceSession).order_by(AttendanceSession.start_time.desc()).all()
    courses = db.query(Course).all()

    return templates.TemplateResponse(
        request=request,
        name="reports.html",
        context={
            "sessions": sessions,
            "courses": courses
        }
    )


@router.get("/session/{session_id}", response_class=HTMLResponse)
def get_session_report(session_id: int, request: Request, db: Session = Depends(get_db)):
    """
    Renders details of a specific attendance session, including absent students
    (those with a registered face profile who did not check in).
    """
    session = db.query(AttendanceSession).filter(AttendanceSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Attendance session not found")

    records = db.query(AttendanceRecord).filter(AttendanceRecord.session_id == session_id).all()
    checked_in_ids = {r.student_id for r in records}

    # Calculate statistics from check-in records
    total_present = sum(1 for r in records if r.status == "Present")
    total_late    = sum(1 for r in records if r.status == "Late")

    # Absent = registered-face students who never submitted an attendance record
    registered_ids = [row[0] for row in db.query(FaceProfile.student_id).all()]
    absent_students = (
        db.query(Student)
        .filter(
            Student.student_id.in_(registered_ids),
            Student.student_id.notin_(checked_in_ids),
        )
        .all()
    )
    total_absent = len(absent_students)

    return templates.TemplateResponse(
        request=request,
        name="reports_detail.html",
        context={
            "session":         session,
            "records":         records,
            "present_count":   total_present,
            "late_count":      total_late,
            "absent_count":    total_absent,
            "absent_students": absent_students,
        }
    )


@router.get("/export/{session_id}")
def export_session_report(session_id: int, db: Session = Depends(get_db)):
    """
    Generates and downloads a CSV report for an attendance session.
    Includes absent students (registered face profile, no check-in record).
    """
    session = db.query(AttendanceSession).filter(AttendanceSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    records = db.query(AttendanceRecord).filter(AttendanceRecord.session_id == session_id).all()
    checked_in_ids = {r.student_id for r in records}

    # Determine absent students
    registered_ids = [row[0] for row in db.query(FaceProfile.student_id).all()]
    absent_students = (
        db.query(Student)
        .filter(
            Student.student_id.in_(registered_ids),
            Student.student_id.notin_(checked_in_ids),
        )
        .all()
    )

    # Create CSV memory buffer
    output = io.StringIO()
    writer = csv.writer(output)

    # Write session header rows
    writer.writerow(["Course Code", "Course Name", "Session Date", "Start Time", "End Time"])
    writer.writerow([
        session.course.course_code, session.course.course_name,
        session.session_date.strftime("%Y-%m-%d"),
        session.start_time.strftime("%H:%M"), session.end_time.strftime("%H:%M")
    ])
    writer.writerow([])  # spacer
    writer.writerow(["Student ID", "Full Name", "Department", "Section", "Check-in Time", "Status"])

    for r in records:
        writer.writerow([
            r.student.student_id,
            r.student.full_name,
            r.student.department,
            r.student.section,
            r.checkin_time.strftime("%Y-%m-%d %H:%M:%S") if r.checkin_time else "N/A",
            r.status
        ])

    # Append absent students at the bottom
    for s in absent_students:
        writer.writerow([s.student_id, s.full_name, s.department, s.section, "N/A", "Absent"])

    output.seek(0)
    filename = f"Attendance_Report_{session.course.course_code}_{session.session_date.strftime('%Y%m%d')}.csv"

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
