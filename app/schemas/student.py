from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class StudentBase(BaseModel):
    student_id: str
    full_name: str
    department: str
    section: str

class StudentCreate(StudentBase):
    pass

class StudentResponse(StudentBase):
    id: int
    registration_date: datetime
    has_registered_face: bool = False

    class Config:
        from_attributes = True
        
class StudentRegisteredResponse(BaseModel):
    student_id: str
    full_name: str
    image_path: Optional[str] = None
    registered_at: Optional[datetime] = None

    class Config:
        from_attributes = True
