from datetime import datetime, timezone


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_midnight(dt: datetime | None = None) -> datetime:
    base = dt or utc_now()
    return datetime(base.year, base.month, base.day, tzinfo=timezone.utc)
