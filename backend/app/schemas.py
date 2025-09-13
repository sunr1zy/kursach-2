from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class PartnerOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    is_admin: bool
    class Config:
        from_attributes = True

class PartnerCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    is_admin: bool = False

class AttributionCreate(BaseModel):
    partner_id: int
    promo_code: Optional[str] = None
    utm_tag: Optional[str] = None

class RevenuePoint(BaseModel):
    date: datetime
    amount_rub: float

class StatsSummary(BaseModel):
    partner_id: int
    users_attributed: int
    payers_count: int
    total_revenue_rub: float
    revenue_subscriptions_rub: float
    revenue_tokens_rub: float
    first_payments_count: int
    timeline: List[RevenuePoint]
    by_promo: Optional["StatsSummarySection"] = None
    by_utm: Optional["StatsSummarySection"] = None

class StatsSummarySection(BaseModel):
    users_attributed: int
    payers_count: int
    total_revenue_rub: float
    revenue_subscriptions_rub: float
    revenue_tokens_rub: float
    first_payments_count: int
    timeline: List[RevenuePoint]

StatsSummary.model_rebuild()
