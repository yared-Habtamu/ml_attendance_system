from fastapi import APIRouter, Depends, HTTPException, Form
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List

from app.database.connection import get_db
from app.models.course import Course
from app.schemas.course import CourseCreate, CourseResponse

router = APIRouter(prefix="/courses", tags=["courses"])

@router.post("/", response_model=CourseResponse)
def create_course(
    course_code: str = Form(...),
    course_name: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Creates a new course record.
    """
    # Check if already exists
    existing = db.query(Course).filter(Course.course_code == course_code.strip()).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Course with code '{course_code}' already exists.")
    
    course = Course(
        course_code=course_code.strip().upper(),
        course_name=course_name.strip()
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    return course

@router.get("/", response_model=List[CourseResponse])
def get_courses(db: Session = Depends(get_db)):
    """
    Lists all courses.
    """
    return db.query(Course).all()

@router.delete("/{course_id}")
def delete_course(course_id: int, db: Session = Depends(get_db)):
    """
    Deletes a course record.
    """
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found.")
    
    db.delete(course)
    db.commit()
    return {"message": "Course deleted successfully"}
