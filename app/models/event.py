from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional


class Event(BaseModel):
    event_name: str
    total_days: str
    event_date: Optional[str] = None
    event_image: List[str] = Field(default_factory=list)
    branch_id: Optional[str] = None
    client_id: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
