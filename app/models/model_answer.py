from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Literal, Optional


class TheoryQuestion(BaseModel):
    question_no: int
    question: str
    model_answer: str
    marks: float = 0.0


class ModelAnswer(BaseModel):
    subject_id: str
    title: str
    exam_type: Literal["mcq", "theory", "mixed"] = "mixed"
    model_answer_text: str
    mcq_answers: dict = Field(default_factory=dict)
    theory_questions: List[TheoryQuestion] = Field(default_factory=list)
    total_marks: float = 100.0
    mcq_marks: float = 40.0
    theory_marks: float = 60.0
    pdf_path: Optional[str] = None
    created_by: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
