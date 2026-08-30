from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from app.core.config import settings
from app.core.database import Base, engine
from app.routers import (
    auth,
    instruments,
    applications,
    inspections,
    validation,
    certificates,
    documents,
    dashboard,
    sync,
    public
)

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for frontend & mobile access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files storage
if os.path.exists(settings.STORAGE_DIR):
    app.mount("/storage", StaticFiles(directory=settings.STORAGE_DIR), name="storage")

# Include Routers
api_v1 = settings.API_V1_STR
app.include_router(auth.router, prefix=api_v1)
app.include_router(instruments.router, prefix=api_v1)
app.include_router(applications.router, prefix=api_v1)
app.include_router(inspections.router, prefix=api_v1)
app.include_router(validation.router, prefix=api_v1)
app.include_router(certificates.router, prefix=api_v1)
app.include_router(documents.router, prefix=api_v1)
app.include_router(dashboard.router, prefix=api_v1)
app.include_router(sync.router, prefix=api_v1)
app.include_router(public.router, prefix=api_v1)

@app.get("/")
def root():
    return {
        "title": settings.PROJECT_NAME,
        "status": "ONLINE",
        "oiml_engine": "OIML R 76-1:2006 Active",
        "docs": "/docs"
    }
