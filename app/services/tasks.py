import asyncio
from app.celery_app import celery_app
from app.services.terabox.processor import TeraboxProcessor


@celery_app.task
def process_terabox_url(url: str) -> dict:
    processor = TeraboxProcessor()
    return asyncio.run(processor.process(url)).model_dump()
