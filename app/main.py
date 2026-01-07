# app/main.py
import time
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from starlette.middleware.gzip import GZipMiddleware
from starlette.middleware.cors import CORSMiddleware
from app.core.logging import setup_logging
from app.core.cache import init_redis, shutdown_redis
from app.api.tenant import router as tenants_router
from app.api.health import router as health_router
from app.core.config import settings
from prometheus_client import Counter, Histogram

setup_logging()
logger = logging.getLogger("app")

REQUEST_COUNT = Counter("app_http_requests_total", "Total HTTP requests", ["method", "path", "status"])
REQUEST_LATENCY = Histogram("app_http_request_latency_seconds", "HTTP request latency", ["method", "path"])

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting service: %s", settings.SERVICE_NAME)
    await init_redis()
    yield
    await shutdown_redis()
    logger.info("Shutting down service: %s", settings.SERVICE_NAME)

app = FastAPI(title="Dynamic Multi-tenancy Core", version="0.1.0", lifespan=lifespan)

# Middlewares
app.add_middleware(GZipMiddleware, minimum_size=512)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - start
    path = request.url.path
    REQUEST_COUNT.labels(request.method, path, response.status_code).inc()
    REQUEST_LATENCY.labels(request.method, path).observe(elapsed)
    return response

# Routers
app.include_router(tenants_router)
app.include_router(health_router)
