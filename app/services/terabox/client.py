import httpx
from app.core.config import settings
from app.schemas.terabox import TeraboxMetadata


class TeraboxClient:
    def __init__(self) -> None:
        self.base_url = settings.terabox_api_url
        self.api_key = settings.terabox_api_key

    async def fetch_metadata(self, url: str) -> TeraboxMetadata:
        headers = {"Authorization": f"Bearer {self.api_key}"}
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.base_url}/metadata",
                json={"url": url},
                headers=headers,
            )
            response.raise_for_status()
            payload = response.json()
        return TeraboxMetadata(**payload)
