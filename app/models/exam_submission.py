from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal, Optional


class ExamSubmission(BaseModel):
    student_id: str
    student_email: str
    subject_id: str
    model_answer_id: str
    title: str
    pdf_path: str
    extracted_text: Optional[str] = None
    ocr_status: Literal["pending", "completed", "failed"] = "pending"
    check_status: Literal["pending", "processing", "completed", "failed"] = "pending"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
