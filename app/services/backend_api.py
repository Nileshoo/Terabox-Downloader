import httpx
from app.core.config import settings
from app.schemas.terabox import TeraboxMetadata


async def fetch_metadata(url: str) -> TeraboxMetadata:
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(f"{settings.api_base_url}/terabox/metadata", json={"url": url})
        response.raise_for_status()
        return TeraboxMetadata(**response.json())


async def fetch_stream(url: str) -> dict:
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(f"{settings.api_base_url}/terabox/stream", json={"url": url})
        response.raise_for_status()
        return response.json()


async def fetch_download(url: str) -> dict:
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(f"{settings.api_base_url}/terabox/download", json={"url": url})
        response.raise_for_status()
        return response.json()
