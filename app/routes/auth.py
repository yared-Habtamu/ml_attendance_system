from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.student import Student
from app.models.face_profile import FaceProfile

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/verify-student")
def verify_student(
    student_id: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Verifies if a student ID exists and returns their registration status.
    Used by front-end to check if a student needs face registration or check-in.
    """
    student = db.query(Student).filter(Student.student_id == student_id.strip()).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student ID not found in system.")
        
    face_profile = db.query(FaceProfile).filter(FaceProfile.student_id == student.student_id).first()
    
    return {
        "student_id": student.student_id,
        "full_name": student.full_name,
        "is_registered": face_profile is not None
    }
