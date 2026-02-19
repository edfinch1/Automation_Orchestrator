from pydantic import BaseModel
from typing import Optional


class EcomWebhook(BaseModel):
    customer_email: str
    message: str
    order_id: Optional[str] = None
    lifetime_spend: float = 0.0  # Used to prioritize VIPs
    platform: str = "Shopify"


class AIIntelligence(BaseModel):
    intent: str      # PURCHASE, REFUND, WISMO, SPAM
    urgency: int     # 1-10
    sentiment: str   # POSITIVE, NEUTRAL, NEGATIVE
    is_vip: bool
    summary: str
