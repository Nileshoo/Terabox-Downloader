from app.schemas.terabox import TeraboxMetadata


def download_response(metadata: TeraboxMetadata) -> dict:
    return {
        "download_url": metadata.download_url,
        "title": metadata.title,
        "size_mb": metadata.size_mb,
    }
