from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import List, Literal, Optional

from app.models.user import Permission


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    user_type: Literal["superAdmin", "admin", "modertor", "client", "user"] = "user"
    allowed_pages: List[str] = Field(default_factory=list)
    permissions: List[Permission] = Field(default_factory=list)
    client_id: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    user_type: str
    status: str
    allowed_pages: List[str] = Field(default_factory=list)
    permissions: List[Permission] = Field(default_factory=list)
    client_id: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
