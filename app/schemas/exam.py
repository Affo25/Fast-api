from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import List, Literal, Optional


class StudentSignup(BaseModel):
    name: str
    email: EmailStr
    password: str


class ExamSubjectCreate(BaseModel):
    name: str
    code: str
    description: Optional[str] = None


class TheoryQuestionInput(BaseModel):
    question_no: int
    question: str
    model_answer: str
    marks: float = 0.0


class ModelAnswerCreate(BaseModel):
    subject_id: str
    title: str
    exam_type: Literal["mcq", "theory", "mixed"] = "mixed"
    model_answer_text: str
    mcq_answers: dict = Field(default_factory=dict)
    theory_questions: List[TheoryQuestionInput] = Field(default_factory=list)
    total_marks: float = 100.0
    mcq_marks: float = 40.0
    theory_marks: float = 60.0


class ModelAnswerUpdate(BaseModel):
    subject_id: Optional[str] = None
    title: Optional[str] = None
    exam_type: Optional[Literal["mcq", "theory", "mixed"]] = None
    model_answer_text: Optional[str] = None
    mcq_answers: Optional[dict] = None
    theory_questions: Optional[List[TheoryQuestionInput]] = None
    total_marks: Optional[float] = None
    mcq_marks: Optional[float] = None
    theory_marks: Optional[float] = None


class ManualResultEdit(BaseModel):
    mcq_score: Optional[float] = None
    theory_score: Optional[float] = None
    total_score: Optional[float] = None
    overall_feedback: Optional[str] = None
    theory_results: Optional[List[dict]] = None


class StudentMcqSubmit(BaseModel):
    subject_id: str
    model_answer_id: str
    title: str
    question_key: str = "Q1"
    answer: str
