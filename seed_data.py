import sys
import os
from datetime import date, datetime, timedelta
import random

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from app.core.database import SessionLocal, Base, engine
from app.core.security import get_password_hash
from app.models import (
    User, SchoolClass, Section, Subject, Student, Teacher,
    Attendance, FeeStructure, Payment, Exam, Mark, TaskExecution, Notification
)

def seed_database():
    print("Initializing Database tables...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        print("Seeding Users & Roles (Admin, Teacher, Student, Accountant)...")
        users = [
            User(email="admin@eduflow.com", hashed_password=get_password_hash("admin123"), full_name="Dr. Rajesh Sharma (Admin)", role="Admin"),
            User(email="teacher@eduflow.com", hashed_password=get_password_hash("teacher123"), full_name="Prof. Sunita Verma (Teacher)", role="Teacher"),
            User(email="student@eduflow.com", hashed_password=get_password_hash("student123"), full_name="Aarav Kumar (Student)", role="Student"),
            User(email="accountant@eduflow.com", hashed_password=get_password_hash("accountant123"), full_name="Mr. Vikram Singh (Accountant)", role="Accountant"),
        ]
        db.add_all(users)
        db.commit()

        print("Seeding Classes & Sections...")
        c10 = SchoolClass(name="Class 10", code="C10")
        c12 = SchoolClass(name="Class 12", code="C12")
        db.add_all([c10, c12])
        db.commit()

        sec_a = Section(name="Section A", class_id=c10.id)
        sec_b = Section(name="Section B", class_id=c10.id)
        sec_c12 = Section(name="Section A", class_id=c12.id)
        db.add_all([sec_a, sec_b, sec_c12])
        db.commit()

        print("Seeding Subjects...")
        subjects = [
            Subject(name="Mathematics", code="MATH101", class_id=c10.id),
            Subject(name="Science", code="SCI101", class_id=c10.id),
            Subject(name="English", code="ENG101", class_id=c10.id),
            Subject(name="Social Studies", code="SST101", class_id=c10.id),
            Subject(name="Computer Science", code="CS101", class_id=c10.id),
        ]
        db.add_all(subjects)
        db.commit()

        print("Seeding Teachers...")
        teachers = [
            Teacher(employee_id="TCH-001", first_name="Sunita", last_name="Verma", email="teacher@eduflow.com", phone_number="9876543210", qualification="M.Sc Mathematics", assigned_subject="Mathematics", assigned_class="Class 10"),
            Teacher(employee_id="TCH-002", first_name="Ananya", last_name="Roy", email="ananya@eduflow.com", phone_number="9876543211", qualification="Ph.D Physics", assigned_subject="Science", assigned_class="Class 10"),
            Teacher(employee_id="TCH-003", first_name="Karan", last_name="Mehta", email="karan@eduflow.com", phone_number="9876543212", qualification="M.A English", assigned_subject="English", assigned_class="Class 12"),
            Teacher(employee_id="TCH-004", first_name="Pooja", last_name="Sharma", email="pooja@eduflow.com", phone_number="9876543213", qualification="M.Tech CS", assigned_subject="Computer Science", assigned_class="Class 10"),
        ]
        db.add_all(teachers)
        db.commit()

        print("Seeding Students...")
        first_names = ["Aarav", "Ananya", "Rohan", "Isha", "Vihaan", "Diya", "Kabir", "Sanya", "Aditya", "Meera", "Vivaan", "Riya", "Dev", "Priya", "Arjun", "Kavya", "Reyansh", "Anushka", "Atharv", "Sneha"]
        last_names = ["Kumar", "Sharma", "Verma", "Gupta", "Singh", "Joshi", "Patel", "Reddy", "Nair", "Das", "Rao", "Chawla", "Bhat", "Shah", "Malhotra", "Mehta", "Chopra", "Saxena", "Sen", "Yadav"]

        students = []
        for i in range(20):
            fn = first_names[i]
            ln = last_names[i]
            adm = f"ADM-2026-{101+i}"
            roll = f"100{1+i}"
            sec_id = sec_a.id if i < 10 else sec_b.id
            s = Student(
                admission_no=adm,
                roll_no=roll,
                first_name=fn,
                last_name=ln,
                class_id=c10.id,
                section_id=sec_id,
                gender="Female" if i % 2 == 1 else "Male",
                parent_name=f"{ln} Parent",
                phone_number=f"98000000{i:02d}",
                email=f"{fn.lower()}.{ln.lower()}@student.com",
                address="123 Academic Colony, City Center",
                status="Active"
            )
            students.append(s)
        db.add_all(students)
        db.commit()

        print("Seeding Attendance Records...")
        today = date.today()
        statuses = ["Present", "Present", "Present", "Present", "Present", "Absent", "Late"]
        for s in students:
            for d_offset in range(7):
                att_date = today - timedelta(days=d_offset)
                st = random.choice(statuses)
                att = Attendance(student_id=s.id, date=att_date, status=st)
                db.add(att)
        db.commit()

        print("Seeding Fee Payments...")
        for i, s in enumerate(students):
            amt = 15000.0 if i % 2 == 0 else 7500.0
            st_val = "Paid" if amt == 15000.0 else "Partial"
            p = Payment(
                student_id=s.id,
                receipt_no=f"REC-2026-{500+i}",
                amount_paid=amt,
                total_amount=15000.0,
                payment_mode="Online" if i % 3 == 0 else "Cash",
                status=st_val
            )
            db.add(p)
        db.commit()

        print("Seeding Exams & Marks...")
        mid_term = Exam(title="Mid-Term Examination 2026", academic_year="2025-2026", start_date=today - timedelta(days=15), end_date=today - timedelta(days=10))
        db.add(mid_term)
        db.commit()

        for s in students:
            for sub in subjects:
                obtt = random.randint(65, 98)
                grade = "A+" if obtt >= 90 else ("A" if obtt >= 80 else "B")
                m = Mark(exam_id=mid_term.id, student_id=s.id, subject_id=sub.id, marks_obtained=float(obtt), max_marks=100.0, grade=grade)
                db.add(m)
        db.commit()

        print("Seeding Task Orchestration Log History (Project 2)...")
        tasks_seed = [
            TaskExecution(task_name="Daily Attendance Summary", status="Completed", execution_time_ms=145.2, retry_count=0, log_output="SUCCESS: Attendance summary generated for 20 students (92% present)."),
            TaskExecution(task_name="Fee Reminder Dispatcher", status="Completed", execution_time_ms=210.8, retry_count=0, log_output="SUCCESS: Sent fee reminders to 10 parent accounts."),
            TaskExecution(task_name="Weekly Performance Reports", status="Completed", execution_time_ms=450.0, retry_count=0, log_output="SUCCESS: Performance metrics compiled across 10 classes."),
            TaskExecution(task_name="Database Auto Backup", status="Completed", execution_time_ms=88.4, retry_count=0, log_output="SUCCESS: PostgreSQL database backup completed successfully."),
            TaskExecution(task_name="Daily Attendance Summary", status="Failed", execution_time_ms=320.1, retry_count=1, log_output="ERROR: SMTP connection timeout during email dispatch."),
        ]
        db.add_all(tasks_seed)
        db.commit()

        print("Database Seeding Completed Successfully! Demo credentials:")
        print("  Admin:      admin@eduflow.com / admin123")
        print("  Teacher:    teacher@eduflow.com / teacher123")
        print("  Student:    student@eduflow.com / student123")
        print("  Accountant: accountant@eduflow.com / accountant123")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
