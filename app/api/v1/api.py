# app/api/v1/api.py

from fastapi import APIRouter
from app.api.v1.endpoints import auth, exam_admin, exam_student, super_admin, user

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(user.router, prefix="/users", tags=["Users"])
api_router.include_router(super_admin.router, prefix="/super-admin", tags=["Super Admin"])
api_router.include_router(exam_student.router, prefix="/exam/student", tags=["Exam - Student"])
api_router.include_router(exam_admin.router, prefix="/exam/admin", tags=["Exam - Admin"])