from pydantic import BaseModel
from datetime import datetime, date
from app.schemas.course import CourseResponse

class SessionBase(BaseModel):
    course_id: int
    start_time: datetime
    end_time: datetime
    session_date: date

class SessionCreate(BaseModel):
    course_id: int
    duration_minutes: int = 60

class SessionResponse(SessionBase):
    id: int
    course: CourseResponse

    class Config:
        from_attributes = True
