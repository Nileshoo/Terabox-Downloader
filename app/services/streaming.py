from app.schemas.terabox import TeraboxMetadata


def select_best_quality(metadata: TeraboxMetadata) -> str | None:
    if not metadata.qualities:
        return None
    preferred = ["1080p", "720p", "480p"]
    for quality in preferred:
        if quality in metadata.qualities:
            return quality
    return metadata.qualities[0]


def stream_response(metadata: TeraboxMetadata) -> dict:
    return {
        "stream_url": metadata.stream_url,
        "quality": select_best_quality(metadata),
        "thumbnail_url": metadata.thumbnail_url,
        "title": metadata.title,
    }
