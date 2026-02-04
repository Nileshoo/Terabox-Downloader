from datetime import datetime
from pydantic import BaseModel


class UserRead(BaseModel):
    id: int
    telegram_id: int
    username: str | None
    tier: str
    daily_count: int
    custom_daily_limit: int | None
    last_reset: datetime | None
    premium_expiry: datetime | None
    is_banned: bool
    created_at: datetime

    class Config:
        from_attributes = True
