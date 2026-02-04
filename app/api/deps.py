from fastapi import Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.core.config import settings


async def get_db() -> AsyncSession:
    async for session in get_session():
        yield session


def admin_auth(x_admin_token: str | None = Header(default=None)) -> None:
    if not x_admin_token or x_admin_token not in [str(admin_id) for admin_id in settings.telegram_admin_ids]:
        raise HTTPException(status_code=403, detail="Admin access required")
