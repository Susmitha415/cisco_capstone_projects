from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import structlog

from app.db.database import engine
from app.db import models as db_models
from app.routes.devices import router
from app.routes.analytics import router as analytics_router
from app.logging_config import configure_logging
from app.middleware.request_id import RequestIdMiddleware
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError

configure_logging()

@asynccontextmanager
async def lifespan(application: FastAPI):
	db_models.Base.metadata.create_all(bind=engine)
	yield


app = FastAPI(title="NetPulse", description="Persistent SQLite device monitoring architecture exercise", docs_url=None, lifespan=lifespan)
app.mount("/swagger-assets", StaticFiles(directory=Path(__file__).parent / "static"), name="swagger-assets")
app.add_middleware(RequestIdMiddleware)
app.include_router(router)
app.include_router(analytics_router)


@app.exception_handler(DeviceAlreadyExistsError)
async def device_already_exists_handler(request: Request, error: DeviceAlreadyExistsError):
	structlog.get_logger("netpulse.errors").warning("domain_error", error_type="DeviceAlreadyExistsError", device_id=str(error))
	return JSONResponse(status_code=409, content={"detail": "Device ID already exists"})


@app.exception_handler(DeviceNotFoundError)
async def device_not_found_handler(request: Request, error: DeviceNotFoundError):
	structlog.get_logger("netpulse.errors").warning("domain_error", error_type="DeviceNotFoundError", device_id=str(error))
	return JSONResponse(status_code=404, content={"detail": "Device not found"})


@app.get("/docs", include_in_schema=False)
def swagger_docs():
	return get_swagger_ui_html(
		openapi_url=app.openapi_url,
		title="NetPulse - Swagger UI",
		swagger_js_url="/swagger-assets/swagger-ui-bundle.js",
		swagger_css_url="/swagger-assets/swagger-ui.css",
		swagger_favicon_url="/swagger-assets/favicon-32x32.png",
	)