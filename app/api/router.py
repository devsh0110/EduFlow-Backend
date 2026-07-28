from fastapi import APIRouter
from app.api import auth, students, teachers, academics, attendance, fees, exams, tasks, analytics

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(students.router)
api_router.include_router(teachers.router)
api_router.include_router(academics.router)
api_router.include_router(attendance.router)
api_router.include_router(fees.router)
api_router.include_router(exams.router)
api_router.include_router(tasks.router)
api_router.include_router(analytics.router)
