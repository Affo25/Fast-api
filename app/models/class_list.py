from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional


class ClassList(BaseModel):
    code: str
    name: str
    class_code: Optional[str] = None
    date_from: str
    date_to: str
    subject_ids: List[str] = Field(default_factory=list)
    branch_id: Optional[str] = None
    client_id: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
