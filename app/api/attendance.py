from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models import Attendance, Student
from app.schemas import AttendanceEntry

router = APIRouter(prefix="/attendance", tags=["Attendance Management - Project 1"])

@router.get("/today")
def get_today_attendance(class_id: int = 1, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    today = date.today()
    students = db.query(Student).filter(Student.class_id == class_id).all()
    records = []
    for s in students:
        att = db.query(Attendance).filter(Attendance.student_id == s.id, Attendance.date == today).first()
        records.append({
            "student_id": s.id,
            "roll_no": s.roll_no,
            "student_name": f"{s.first_name} {s.last_name}",
            "status": att.status if att else "Present",
            "date": str(today)
        })
    return records

@router.post("/mark")
def mark_attendance(
    entries: List[AttendanceEntry],
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["Admin", "Teacher"]))
):
    updated = 0
    for entry in entries:
        existing = db.query(Attendance).filter(
            Attendance.student_id == entry.student_id,
            Attendance.date == entry.date
        ).first()
        if existing:
            existing.status = entry.status
            existing.remarks = entry.remarks
        else:
            new_att = Attendance(**entry.model_dump())
            db.add(new_att)
        updated += 1
    db.commit()
    return {"message": f"Successfully marked attendance for {updated} students."}
