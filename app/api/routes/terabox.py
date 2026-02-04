from fastapi import APIRouter, HTTPException
from app.schemas.terabox import TeraboxRequest, TeraboxMetadata
from app.services.terabox.processor import TeraboxProcessor
from app.services.streaming import stream_response
from app.services.downloads import download_response
from app.services.tasks import process_terabox_url

router = APIRouter(prefix="/terabox", tags=["terabox"])


@router.post("/metadata", response_model=TeraboxMetadata)
async def get_metadata(payload: TeraboxRequest) -> TeraboxMetadata:
    processor = TeraboxProcessor()
    return await processor.process(str(payload.url))


@router.post("/queue")
async def queue_metadata(payload: TeraboxRequest) -> dict:
    task = process_terabox_url.delay(str(payload.url))
    return {"task_id": task.id}


@router.post("/stream")
async def stream(payload: TeraboxRequest) -> dict:
    processor = TeraboxProcessor()
    metadata = await processor.process(str(payload.url))
    if not metadata.stream_url:
        raise HTTPException(status_code=404, detail="Stream URL not available")
    return stream_response(metadata)


@router.post("/download")
async def download(payload: TeraboxRequest) -> dict:
    processor = TeraboxProcessor()
    metadata = await processor.process(str(payload.url))
    if not metadata.download_url:
        raise HTTPException(status_code=404, detail="Download URL not available")
    return download_response(metadata)
