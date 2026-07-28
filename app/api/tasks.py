from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models import TaskExecution
from app.schemas import TaskExecutionResponse
from app.tasks.task_manager import TaskManager
from app.tasks.scheduled_jobs import (
    job_attendance_summary_email,
    job_fee_reminder_dispatcher,
    job_weekly_performance_reports,
    job_database_auto_backup
)

router = APIRouter(prefix="/tasks", tags=["Task Orchestration Module - Project 2"])

JOB_MAP = {
    "Daily Attendance Summary": job_attendance_summary_email,
    "Fee Reminder Dispatcher": job_fee_reminder_dispatcher,
    "Weekly Performance Reports": job_weekly_performance_reports,
    "Database Auto Backup": job_database_auto_backup
}

@router.get("/status", response_model=List[TaskExecutionResponse])
def get_task_status(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return db.query(TaskExecution).order_by(TaskExecution.id.desc()).limit(50).all()

@router.post("/trigger/{task_name}")
def trigger_task(
    task_name: str,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["Admin"]))
):
    if task_name not in JOB_MAP:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown task '{task_name}'. Available: {list(JOB_MAP.keys())}"
        )
    job_func = JOB_MAP[task_name]
    record = TaskManager.run_task(db, task_name, job_func, db)
    return {
        "message": f"Task '{task_name}' executed successfully.",
        "task_id": record.id,
        "status": record.status,
        "execution_time_ms": record.execution_time_ms,
        "log_output": record.log_output
    }

@router.post("/retry/{task_id}")
def retry_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_role(["Admin"]))
):
    task_record = db.query(TaskExecution).filter(TaskExecution.id == task_id).first()
    if not task_record:
        raise HTTPException(status_code=404, detail="Task record not found")
    
    job_func = JOB_MAP.get(task_record.task_name, job_attendance_summary_email)
    record = TaskManager.retry_task(db, task_id, lambda: job_func(db))
    return {
        "message": f"Task ID {task_id} retried.",
        "status": record.status,
        "execution_time_ms": record.execution_time_ms,
        "log_output": record.log_output
    }
