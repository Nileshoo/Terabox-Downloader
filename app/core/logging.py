from loguru import logger
from app.core.config import settings


def configure_logging() -> None:
    logger.remove()
    logger.add(
        sink=lambda message: print(message, end=""),
        level=settings.log_level,
        enqueue=True,
        backtrace=True,
        diagnose=False,
    )
