from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.routes import analysis, health, incidents, logs, metrics

app = FastAPI(
    title=settings.app_title,
    version=settings.app_version,
    description="Detects application problems and suggests probable root causes.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(metrics.router, prefix="/api")
app.include_router(logs.router, prefix="/api")
app.include_router(analysis.router, prefix="/api")
app.include_router(incidents.router, prefix="/api")