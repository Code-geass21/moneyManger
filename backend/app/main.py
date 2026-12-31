import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import (
    accounts,
    attachments,
    auth,
    backup,
    bookmarks,
    budgets,
    cards,
    categories,
    currencies,
    custom_fields,
    events,
    exporter,
    goals,
    groups,
    health,
    importer,
    logs,
    meta,
    notes,
    repeats,
    stats,
    tags,
    transactions,
)
from app.api import (
    settings as settings_api,
)
from app.config import get_settings
from app.migrate import run_migrations

settings = get_settings()
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("money.app")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info("Starting Money Manager API v%s", settings.app_version)
    run_migrations()
    yield
    logger.info("Shutting down Money Manager API")


app = FastAPI(
    title="Money Manager API",
    version=settings.app_version,
    lifespan=lifespan,
)


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    req_id = getattr(request.state, "request_id", None)
    logger.exception("Unhandled error (request_id=%s): %s", req_id, exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "request_id": req_id},
    )


# Phase 0 live routers
for router_mod in (health, meta, auth, settings_api, logs, events):
    app.include_router(router_mod.router, prefix="/api")

# Phased domain routers (wired as 501 stubs until their phase)
for router_mod in (
    accounts,
    groups,
    categories,
    tags,
    transactions,
    repeats,
    bookmarks,
    budgets,
    stats,
    cards,
    currencies,
    notes,
    attachments,
    goals,
    custom_fields,
    importer,
    exporter,
    backup,
):
    app.include_router(router_mod.router, prefix="/api")
