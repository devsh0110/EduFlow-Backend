from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
import uuid
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models import Payment, Student, FeeStructure
from app.schemas import PaymentCreate

router = APIRouter(prefix="/fees", tags=["Fee Management - Project 1"])

@router.get("/summary")
def get_fee_summary(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    students_count = db.query(Student).count()
    payments = db.query(Payment).all()
    total_collected = sum(p.amount_paid for p in payments)
    total_expected = students_count * 15000.0
    pending = max(0.0, total_expected - total_collected)

    return {
        "total_collected": total_collected,
        "pending_dues": pending,
        "total_expected": total_expected,
        "recent_payments_count": len(payments)
    }

@router.get("/history")
def get_payment_history(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    payments = db.query(Payment).all()
    res = []
    for p in payments:
        student = db.query(Student).filter(Student.id == p.student_id).first()
        res.append({
            "id": p.id,
            "receipt_no": p.receipt_no,
            "student_name": f"{student.first_name} {student.last_name}" if student else "Unknown",
            "amount_paid": p.amount_paid,
            "total_amount": p.total_amount,
            "payment_mode": p.payment_mode,
            "status": p.status,
            "date": p.payment_date.strftime("%Y-%m-%d %H:%M")
        })
    return res

@router.post("/pay")
def record_payment(
    payment_in: PaymentCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["Admin", "Accountant"]))
):
    receipt = f"REC-{uuid.uuid4().hex[:8].upper()}"
    payment = Payment(
        student_id=payment_in.student_id,
        receipt_no=receipt,
        amount_paid=payment_in.amount_paid,
        total_amount=payment_in.total_amount,
        payment_mode=payment_in.payment_mode,
        status="Paid" if payment_in.amount_paid >= payment_in.total_amount else "Partial"
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return {"message": "Payment recorded successfully", "receipt_no": receipt, "id": payment.id}
