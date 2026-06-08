from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import List, Literal, Optional

from app.models.user import Permission


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    user_type: Literal["superAdmin", "admin", "modertor", "client", "user"] = "user"
    status: Literal["active", "inactive"] = "active"
    allowed_pages: List[str] = Field(default_factory=list)
    permissions: List[Permission] = Field(default_factory=list)
    client_id: Optional[str] = None


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    user_type: Optional[Literal["superAdmin", "admin", "modertor", "client", "user"]] = None
    status: Optional[Literal["active", "inactive"]] = None
    allowed_pages: Optional[List[str]] = None
    permissions: Optional[List[Permission]] = None
    client_id: Optional[str] = None


class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str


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
