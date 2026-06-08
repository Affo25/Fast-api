from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Literal, Optional


class McqResult(BaseModel):
    question: str
    student_answer: Optional[str] = None
    correct_answer: Optional[str] = None
    is_correct: bool = False
    marks_awarded: float = 0.0


class TheoryResult(BaseModel):
    question_no: int
    question: str
    student_answer: str = ""
    model_answer: str = ""
    marks_awarded: float = 0.0
    max_marks: float = 0.0
    ai_feedback: str = ""
    manually_edited: bool = False


class ExamResult(BaseModel):
    submission_id: str
    student_id: str
    subject_id: str
    model_answer_id: str
    mcq_results: List[McqResult] = Field(default_factory=list)
    theory_results: List[TheoryResult] = Field(default_factory=list)
    mcq_score: float = 0.0
    theory_score: float = 0.0
    total_score: float = 0.0
    total_marks: float = 100.0
    percentage: float = 0.0
    overall_feedback: str = ""
    status: Literal["auto", "manually_edited"] = "auto"
    checked_by: Literal["system", "admin"] = "system"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
