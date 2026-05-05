from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class UserCreate(BaseModel):
    email: EmailStr
    phone: str
    password: str
    name:str
    role:str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    phone: str
    name:str
    role: str
    created_at: datetime
    last_login_at: Optional[datetime]