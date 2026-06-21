from pydantic import BaseModel
from datetime import datetime
from app.schemas.student import StudentResponse

class AttendanceRecordResponse(BaseModel):
    id: int
    student_id: str
    session_id: int
    checkin_time: datetime
    status: str
    student: StudentResponse

    class Config:
        from_attributes = True

class AttendanceSubmit(BaseModel):
    student_id: str
    session_id: int
    image_base64: str  # Student uploads selfie as base64 data URL
