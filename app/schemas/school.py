from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import List, Literal, Optional


class SchoolCreate(BaseModel):
    name: str
    code: str
    email: EmailStr
    contact: str
    subdomain: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    logo: Optional[str] = None
    subscription_plan: Literal["basic", "standard", "premium"] = "basic"
    max_students: int = 100
    max_staff: int = 20
    allowed_modules: List[str] = Field(default_factory=list)
    admin_name: str
    admin_email: EmailStr
    admin_password: str


class SchoolUpdate(BaseModel):
    name: Optional[str] = None
    contact: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    logo: Optional[str] = None
    max_students: Optional[int] = None
    max_staff: Optional[int] = None
    allowed_modules: Optional[List[str]] = None


class SubscriptionCreate(BaseModel):
    plan: Literal["basic", "standard", "premium"]
    amount: float
    currency: str = "USD"
    billing_cycle: Literal["monthly", "yearly"] = "monthly"
    start_date: datetime
    end_date: datetime
    payment_method: Optional[str] = None
    transaction_id: Optional[str] = None
    notes: Optional[str] = None
