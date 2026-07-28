from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models import Exam, Mark, Student, Subject
from app.schemas import MarkEntry

router = APIRouter(prefix="/exams", tags=["Examination & Results - Project 1"])

@router.get("")
def list_exams(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return db.query(Exam).all()

@router.get("/{exam_id}/marks")
def get_exam_marks(exam_id: int, class_id: int = 1, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    students = db.query(Student).filter(Student.class_id == class_id).all()
    subjects = db.query(Subject).all()
    
    rows = []
    for s in students:
        marks_dict = {}
        for sub in subjects:
            m = db.query(Mark).filter(Mark.exam_id == exam_id, Mark.student_id == s.id, Mark.subject_id == sub.id).first()
            marks_dict[sub.code] = m.marks_obtained if m else 0.0
        
        obtained = sum(marks_dict.values())
        max_total = len(subjects) * 100
        pct = round((obtained / max_total * 100), 1) if max_total > 0 else 0
        gpa = round(pct / 10.0, 1)

        rows.append({
            "student_id": s.id,
            "roll_no": s.roll_no,
            "student_name": f"{s.first_name} {s.last_name}",
            "marks": marks_dict,
            "total_obtained": obtained,
            "percentage": pct,
            "gpa": gpa
        })
    return {"exam_id": exam_id, "students": rows, "subjects": [{"id": sub.id, "code": sub.code, "name": sub.name} for sub in subjects]}

@router.post("/marks")
def save_marks(
    entries: List[MarkEntry],
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["Admin", "Teacher"]))
):
    for entry in entries:
        m = db.query(Mark).filter(
            Mark.exam_id == entry.exam_id,
            Mark.student_id == entry.student_id,
            Mark.subject_id == entry.subject_id
        ).first()
        grade = "A+" if entry.marks_obtained >= 90 else ("A" if entry.marks_obtained >= 80 else ("B" if entry.marks_obtained >= 70 else "C"))
        if m:
            m.marks_obtained = entry.marks_obtained
            m.grade = grade
        else:
            new_mark = Mark(
                exam_id=entry.exam_id,
                student_id=entry.student_id,
                subject_id=entry.subject_id,
                marks_obtained=entry.marks_obtained,
                max_marks=entry.max_marks,
                grade=grade
            )
            db.add(new_mark)
    db.commit()
    return {"message": f"Successfully updated {len(entries)} exam marks."}
