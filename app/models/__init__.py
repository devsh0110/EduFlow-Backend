from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, Float, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base

class UserRole(str, enum.Enum):
    ADMIN = "Admin"
    TEACHER = "Teacher"
    STUDENT = "Student"
    ACCOUNTANT = "Accountant"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default="Student", nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    student_profile = relationship("Student", uselist=False, back_populates="user")
    teacher_profile = relationship("Teacher", uselist=False, back_populates="user")

class SchoolClass(Base):
    __tablename__ = "classes"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True) # e.g. "Class 10"
    code = Column(String(20), nullable=False) # e.g. "C10"
    created_at = Column(DateTime, default=datetime.utcnow)

    sections = relationship("Section", back_populates="school_class", cascade="all, delete-orphan")
    students = relationship("Student", back_populates="school_class")
    subjects = relationship("Subject", back_populates="school_class")

class Section(Base):
    __tablename__ = "sections"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False) # e.g. "A", "B"
    class_id = Column(Integer, ForeignKey("classes.id"), nullable=False)

    school_class = relationship("SchoolClass", back_populates="sections")
    students = relationship("Student", back_populates="section")

class Subject(Base):
    __tablename__ = "subjects"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False) # e.g. "Mathematics"
    code = Column(String(50), nullable=False) # e.g. "MATH101"
    class_id = Column(Integer, ForeignKey("classes.id"), nullable=True)

    school_class = relationship("SchoolClass", back_populates="subjects")
    marks = relationship("Mark", back_populates="subject")

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    admission_no = Column(String(50), unique=True, index=True, nullable=False)
    roll_no = Column(String(50), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    date_of_birth = Column(Date, nullable=True)
    gender = Column(String(20), default="Male")
    class_id = Column(Integer, ForeignKey("classes.id"), nullable=False)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=False)
    parent_name = Column(String(100), nullable=True)
    phone_number = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    address = Column(Text, nullable=True)
    photo_url = Column(String(255), nullable=True)
    status = Column(String(20), default="Active")
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="student_profile")
    school_class = relationship("SchoolClass", back_populates="students")
    section = relationship("Section", back_populates="students")
    attendances = relationship("Attendance", back_populates="student")
    payments = relationship("Payment", back_populates="student")
    marks = relationship("Mark", back_populates="student")

class Teacher(Base):
    __tablename__ = "teachers"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    employee_id = Column(String(50), unique=True, index=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False)
    phone_number = Column(String(20), nullable=True)
    qualification = Column(String(100), nullable=True)
    assigned_subject = Column(String(100), nullable=True)
    assigned_class = Column(String(100), nullable=True)
    joining_date = Column(Date, nullable=True)
    photo_url = Column(String(255), nullable=True)

    user = relationship("User", back_populates="teacher_profile")

class Attendance(Base):
    __tablename__ = "attendance"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    date = Column(Date, nullable=False, index=True)
    status = Column(String(20), nullable=False) # "Present", "Absent", "Late"
    remarks = Column(String(255), nullable=True)

    student = relationship("Student", back_populates="attendances")

class FeeStructure(Base):
    __tablename__ = "fee_structures"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False) # e.g. "Tuition Fee Term 1"
    class_name = Column(String(50), nullable=False)
    amount = Column(Float, nullable=False)
    due_date = Column(Date, nullable=False)
    academic_year = Column(String(20), default="2025-2026")

class Payment(Base):
    __tablename__ = "payments"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    receipt_no = Column(String(50), unique=True, index=True, nullable=False)
    amount_paid = Column(Float, nullable=False)
    total_amount = Column(Float, nullable=False)
    payment_date = Column(DateTime, default=datetime.utcnow)
    payment_mode = Column(String(50), default="Online") # Cash, Card, Online, UPI
    status = Column(String(20), default="Paid") # Paid, Partial, Pending

    student = relationship("Student", back_populates="payments")

class Exam(Base):
    __tablename__ = "exams"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False) # Mid-Term 2026
    academic_year = Column(String(20), default="2025-2026")
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    status = Column(String(20), default="Completed")

    marks = relationship("Mark", back_populates="exam")

class Mark(Base):
    __tablename__ = "marks"
    id = Column(Integer, primary_key=True, index=True)
    exam_id = Column(Integer, ForeignKey("exams.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    marks_obtained = Column(Float, nullable=False)
    max_marks = Column(Float, default=100.0)
    grade = Column(String(5), nullable=True)

    exam = relationship("Exam", back_populates="marks")
    student = relationship("Student", back_populates="marks")
    subject = relationship("Subject", back_populates="marks")

class TaskExecution(Base):
    __tablename__ = "task_executions"
    id = Column(Integer, primary_key=True, index=True)
    task_name = Column(String(100), nullable=False)
    status = Column(String(20), nullable=False) # Running, Completed, Failed
    execution_time_ms = Column(Float, default=0.0)
    retry_count = Column(Integer, default=0)
    log_output = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    message = Column(Text, nullable=False)
    type = Column(String(50), default="info") # info, warning, success
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
