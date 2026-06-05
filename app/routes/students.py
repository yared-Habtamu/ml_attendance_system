from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Request
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.orm import Session
from typing import List
import os

from app.database.connection import get_db
from app.models.student import Student
from app.models.face_profile import FaceProfile
from app.services.face_rec import register_face_profile
from app.utils.csv_helper import parse_student_csv
from app.config import ENCODINGS_DIR, UPLOAD_DIR

router = APIRouter(prefix="/students", tags=["students"])

@router.post("/import")
async def import_students_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Imports students from a CSV file.
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed.")
    
    try:
        contents = await file.read()
        csv_content = contents.decode('utf-8')
        student_data = parse_student_csv(csv_content)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse CSV: {str(e)}")

    imported_count = 0
    skipped_count = 0
    errors = []

    for item in student_data:
        # Check if student already exists
        existing = db.query(Student).filter(Student.student_id == item["student_id"]).first()
        if existing:
            skipped_count += 1
            continue
        
        try:
            student = Student(
                student_id=item["student_id"],
                full_name=item["full_name"],
                department=item["department"],
                section=item["section"]
            )
            db.add(student)
            db.commit()
            imported_count += 1
        except Exception as e:
            db.rollback()
            errors.append(f"Student {item['student_id']}: {str(e)}")

    return {
        "message": f"CSV import finished.",
        "imported": imported_count,
        "skipped": skipped_count,
        "errors": errors
    }

@router.post("/register")
async def register_student_face(
    student_id: str = Form(...),
    image1: UploadFile = File(...),
    image2: UploadFile = File(...),
    image3: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Registers a student's face by receiving 3 images, averaging the facial encodings, 
    and storing reference data.
    """
    # Verify student exists in preloaded database
    student = db.query(Student).filter(Student.student_id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student ID not found in preloaded records. Contact teacher.")

    # Check if student already has a registered profile
    existing_profile = db.query(FaceProfile).filter(FaceProfile.student_id == student_id).first()
    if existing_profile:
        raise HTTPException(status_code=400, detail="Student has already registered their face profile.")

    # Read image bytes
    try:
        img1_bytes = await image1.read()
        img2_bytes = await image2.read()
        img3_bytes = await image3.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail="Failed to read uploaded images.")

    try:
        # Generate face encodings and save reference files
        rel_enc_path, rel_img_path = register_face_profile(
            [img1_bytes, img2_bytes, img3_bytes],
            student_id,
            ENCODINGS_DIR,
            UPLOAD_DIR
        )
        
        # Save to database
        profile = FaceProfile(
            student_id=student_id,
            encoding_path=rel_enc_path,
            image_path=rel_img_path
        )
        db.add(profile)
        db.commit()
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Internal error during registration: {str(e)}")

    return {"message": "Face registered successfully!", "student_id": student_id}

@router.get("/unregistered", response_model=List[dict])
def get_unregistered_students(db: Session = Depends(get_db)):
    """
    Returns a list of students who haven't registered their face profile yet.
    """
    registered_subquery = db.query(FaceProfile.student_id).subquery()
    unregistered = db.query(Student).filter(Student.student_id.notin_(registered_subquery)).all()
    
    return [
        {
            "student_id": s.student_id,
            "full_name": s.full_name,
            "department": s.department,
            "section": s.section
        } for s in unregistered
    ]


@router.get("/search", response_model=List[dict])
def search_students(
    q: str = "",
    department: str = "",
    section: str = "",
    db: Session = Depends(get_db),
):
    """
    Search / filter students by name, department, and/or section.
    All parameters are optional and use case-insensitive partial matching.

    Query params:
        q          - partial match against full_name
        department - partial match against department field
        section    - partial match against section field
    """
    query = db.query(Student)

    if q:
        query = query.filter(Student.full_name.ilike(f"%{q}%"))
    if department:
        query = query.filter(Student.department.ilike(f"%{department}%"))
    if section:
        query = query.filter(Student.section.ilike(f"%{section}%"))

    students = query.order_by(Student.full_name).all()
    registered_ids = {row[0] for row in db.query(FaceProfile.student_id).all()}

    return [
        {
            "student_id":      s.student_id,
            "full_name":       s.full_name,
            "department":      s.department,
            "section":         s.section,
            "face_registered": s.student_id in registered_ids,
        }
        for s in students
    ]
