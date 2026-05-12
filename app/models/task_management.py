from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional


class TaskManagement(BaseModel):
    title: str
    description: Optional[str] = None
    priority: Optional[str] = None
    assigned_to: Optional[str] = None
    assigned_date: str
    end_date: str
    status: Optional[str] = None
    task_image: List[str] = Field(default_factory=list)
    branch_id: Optional[str] = None
    client_id: Optional[str] = None
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
