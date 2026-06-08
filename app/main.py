from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from pathlib import Path

from app.api.v1.api import api_router
from app.core.config import settings

PROJECT_ROOT = Path(__file__).resolve().parent.parent

ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3001",
]

app = FastAPI(
    title="Exam Checker API",
    description="AI-powered exam paper checking system",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"success": False, "message": str(exc)},
    )


@app.on_event("startup")
async def ensure_upload_dir():
    (PROJECT_ROOT / settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)

    from app.services.exam_service import ExamService

    await ExamService().ensure_primary_subject()


app.include_router(api_router, prefix="/api/v1")
