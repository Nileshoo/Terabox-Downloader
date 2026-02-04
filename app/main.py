from fastapi import FastAPI
from app.core.logging import configure_logging
from app.api.routes.health import router as health_router
from app.api.routes.terabox import router as terabox_router
from app.api.routes.payments import router as payments_router
from app.api.routes.admin import router as admin_router


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(title="Terabox Bot API")
    app.include_router(health_router)
    app.include_router(terabox_router)
    app.include_router(payments_router)
    app.include_router(admin_router)
    return app


app = create_app()
