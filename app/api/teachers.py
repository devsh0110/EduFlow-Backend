from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models import Teacher
from app.schemas import TeacherCreate, TeacherResponse

router = APIRouter(prefix="/teachers", tags=["Teacher Management - Project 1"])

@router.get("", response_model=List[TeacherResponse])
def list_teachers(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return db.query(Teacher).all()

@router.post("", response_model=TeacherResponse, status_code=status.HTTP_201_CREATED)
def create_teacher(
    teacher_in: TeacherCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["Admin"]))
):
    existing = db.query(Teacher).filter(Teacher.employee_id == teacher_in.employee_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Teacher with this Employee ID already exists.")
    teacher = Teacher(**teacher_in.model_dump())
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return teacher

@router.delete("/{teacher_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_teacher(teacher_id: int, db: Session = Depends(get_db), current_user = Depends(require_role(["Admin"]))):
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found.")
    db.delete(teacher)
    db.commit()
    return None
