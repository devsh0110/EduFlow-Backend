import time
import traceback
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import TaskExecution

class TaskManager:
    """Project 2 - Task Orchestration System Manager"""
    
    @staticmethod
    def run_task(db: Session, task_name: str, task_func, *args, **kwargs) -> TaskExecution:
        start_time = time.time()
        task_record = TaskExecution(
            task_name=task_name,
            status="Running",
            execution_time_ms=0.0,
            retry_count=0,
            log_output="Execution started..."
        )
        db.add(task_record)
        db.commit()
        db.refresh(task_record)

        try:
            result_log = task_func(*args, **kwargs)
            exec_time = round((time.time() - start_time) * 1000, 2)
            
            task_record.status = "Completed"
            task_record.execution_time_ms = exec_time
            task_record.log_output = f"SUCCESS: {result_log}"
            db.commit()
            db.refresh(task_record)
        except Exception as e:
            exec_time = round((time.time() - start_time) * 1000, 2)
            task_record.status = "Failed"
            task_record.execution_time_ms = exec_time
            task_record.retry_count += 1
            task_record.log_output = f"ERROR: {str(e)}\n{traceback.format_exc()}"
            db.commit()
            db.refresh(task_record)
            
        return task_record

    @staticmethod
    def retry_task(db: Session, task_id: int, task_func) -> TaskExecution:
        task_record = db.query(TaskExecution).filter(TaskExecution.id == task_id).first()
        if not task_record:
            raise ValueError(f"Task with ID {task_id} not found.")
        
        start_time = time.time()
        task_record.status = "Running"
        task_record.retry_count += 1
        db.commit()

        try:
            result_log = task_func()
            exec_time = round((time.time() - start_time) * 1000, 2)
            task_record.status = "Completed"
            task_record.execution_time_ms = exec_time
            task_record.log_output = f"RETRY SUCCESS: {result_log}"
        except Exception as e:
            exec_time = round((time.time() - start_time) * 1000, 2)
            task_record.status = "Failed"
            task_record.execution_time_ms = exec_time
            task_record.log_output = f"RETRY FAILED: {str(e)}"
        
        db.commit()
        db.refresh(task_record)
        return task_record
