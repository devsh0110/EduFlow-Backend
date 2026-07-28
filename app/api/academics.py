from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models import SchoolClass, Section, Subject

router = APIRouter(prefix="/academics", tags=["Academic Management - Project 1"])

@router.post("/classes", status_code=status.HTTP_201_CREATED)
def create_class(
    name: str,
    code: str,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["Admin"]))
):
    existing = db.query(SchoolClass).filter(SchoolClass.code == code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Class with this code already exists.")
    new_class = SchoolClass(name=name, code=code)
    db.add(new_class)
    db.commit()
    db.refresh(new_class)
    return new_class

@router.post("/sections", status_code=status.HTTP_201_CREATED)
def create_section(
    name: str,
    class_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["Admin"]))
):
    new_section = Section(name=name, class_id=class_id)
    db.add(new_section)
    db.commit()
    db.refresh(new_section)
    return new_section

@router.post("/subjects", status_code=status.HTTP_201_CREATED)
def create_subject(
    name: str,
    code: str,
    class_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["Admin"]))
):
    existing = db.query(Subject).filter(Subject.code == code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Subject with this code already exists.")
    new_subject = Subject(name=name, code=code, class_id=class_id)
    db.add(new_subject)
    db.commit()
    db.refresh(new_subject)
    return new_subject

@router.get("/classes")
def get_classes(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    classes = db.query(SchoolClass).all()
    result = []
    for c in classes:
        sections = db.query(Section).filter(Section.class_id == c.id).all()
        result.append({
            "id": c.id,
            "name": c.name,
            "code": c.code,
            "sections": [{"id": s.id, "name": s.name} for s in sections]
        })
    return result

@router.get("/subjects")
def get_subjects(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    subjects = db.query(Subject).all()
    return [{"id": s.id, "name": s.name, "code": s.code, "class_id": s.class_id} for s in subjects]
