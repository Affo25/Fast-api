from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class Entity(BaseModel):
    title: str
    page_key: str
    status: str = "active"
    data_key: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
