from pydantic import BaseModel, HttpUrl


class TeraboxRequest(BaseModel):
    url: HttpUrl


class TeraboxMetadata(BaseModel):
    title: str
    size_mb: int
    duration_seconds: int
    thumbnail_url: str | None
    qualities: list[str]
    stream_url: str | None
    download_url: str | None
