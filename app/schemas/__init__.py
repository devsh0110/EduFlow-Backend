from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import date, datetime

# Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str
    user: dict

class TokenData(BaseModel):
    email: Optional[str] = None

# User Schemas
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: str = "Student"

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    class Config:
        from_attributes = True

# Student Schemas
class StudentCreate(BaseModel):
    admission_no: str
    roll_no: str
    first_name: str
    last_name: str
    class_id: int
    section_id: int
    gender: Optional[str] = "Male"
    parent_name: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None

class StudentResponse(BaseModel):
    id: int
    admission_no: str
    roll_no: str
    first_name: str
    last_name: str
    gender: str
    class_id: int
    section_id: int
    parent_name: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    status: str
    class Config:
        from_attributes = True

# Teacher Schemas
class TeacherCreate(BaseModel):
    employee_id: str
    first_name: str
    last_name: str
    email: EmailStr
    phone_number: Optional[str] = None
    qualification: Optional[str] = None
    assigned_subject: Optional[str] = None
    assigned_class: Optional[str] = None

class TeacherResponse(BaseModel):
    id: int
    employee_id: str
    first_name: str
    last_name: str
    email: str
    phone_number: Optional[str] = None
    qualification: Optional[str] = None
    assigned_subject: Optional[str] = None
    assigned_class: Optional[str] = None
    class Config:
        from_attributes = True

# Attendance Schemas
class AttendanceEntry(BaseModel):
    student_id: int
    date: date
    status: str # Present, Absent, Late
    remarks: Optional[str] = None

# Fee Payment Schemas
class PaymentCreate(BaseModel):
    student_id: int
    amount_paid: float
    total_amount: float
    payment_mode: str = "Online"

# Exam & Marks Schemas
class MarkEntry(BaseModel):
    student_id: int
    subject_id: int
    exam_id: int
    marks_obtained: float
    max_marks: float = 100.0

# Task Schemas
class TaskExecutionResponse(BaseModel):
    id: int
    task_name: str
    status: str
    execution_time_ms: float
    retry_count: int
    log_output: Optional[str]
    created_at: datetime
    class Config:
        from_attributes = True
