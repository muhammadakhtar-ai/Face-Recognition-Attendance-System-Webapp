from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List

class StudentCreate(BaseModel):
    roll_number: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    email: EmailStr
    department: str = Field(..., min_length=1)
    father_name: Optional[str] = ""
    gender: Optional[str] = ""
    education_level: Optional[str] = ""
    class_name: Optional[str] = ""
    section: Optional[str] = ""
    semester: Optional[int] = Field(default=None, ge=1, le=8)

class StudentUpdate(BaseModel):
    roll_number: Optional[str] = None
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    department: Optional[str] = None
    father_name: Optional[str] = None
    gender: Optional[str] = None
    education_level: Optional[str] = None
    class_name: Optional[str] = None
    section: Optional[str] = None
    semester: Optional[int] = Field(default=None, ge=1, le=8)
    is_active: Optional[bool] = None

class FrameCaptureRequest(BaseModel):
    student_id: str
    image: str
    save: bool = True

class TrainRequest(BaseModel):
    min_faces_per_student: int = 15

class RecognizeRequest(BaseModel):
    image: str
    date: Optional[str] = None

class LeaveRequest(BaseModel):
    roll_number: str
    reason: str
    start_date: str
    end_date: str
    leave_type: str = "sick"
    status: str = "pending"
