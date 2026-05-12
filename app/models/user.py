from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Literal, Optional


class Permission(BaseModel):
    key: Optional[str] = None
    component: Optional[str] = None
    add: bool = False
    edit: bool = False
    delete: bool = False


class User(BaseModel):
    name: str
    email: str
    password: str
    plain_password: Optional[str] = None
    user_type: Literal["superAdmin", "admin", "modertor", "client", "user"] = "user"
    allowed_pages: List[str] = Field(default_factory=list)
    status: Literal["active", "inactive"] = "active"
    permissions: List[Permission] = Field(default_factory=list)
    client_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
