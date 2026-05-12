from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal, Optional


class Subscription(BaseModel):
    school_id: str
    plan: Literal["basic", "standard", "premium"] = "basic"
    amount: float = 0.0
    currency: str = "USD"
    billing_cycle: Literal["monthly", "yearly"] = "monthly"
    status: Literal["active", "expired", "cancelled", "trial"] = "trial"
    start_date: datetime
    end_date: datetime
    payment_method: Optional[str] = None
    transaction_id: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
