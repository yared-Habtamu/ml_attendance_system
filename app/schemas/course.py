from pydantic import BaseModel

class CourseBase(BaseModel):
    course_code: str
    course_name: str

class CourseCreate(CourseBase):
    pass

class CourseResponse(CourseBase):
    id: int

    class Config:
        from_attributes = True
