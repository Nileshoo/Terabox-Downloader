from app.schemas.terabox import TeraboxMetadata
from app.services.terabox.client import TeraboxClient
from app.utils.validators import is_valid_terabox_url


class TeraboxProcessor:
    def __init__(self) -> None:
        self.client = TeraboxClient()

    async def process(self, url: str) -> TeraboxMetadata:
        if not is_valid_terabox_url(url):
            raise ValueError("Invalid Terabox URL")
        return await self.client.fetch_metadata(url)
