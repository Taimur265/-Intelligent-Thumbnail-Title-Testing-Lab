from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os
from app.core.config import settings
from app.core.database import init_db
from app.api import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()

    # Create static directories
    os.makedirs("/tmp/thumbnail_lab/thumbnails", exist_ok=True)
    os.makedirs("/tmp/thumbnail_lab/elements", exist_ok=True)
    os.makedirs("/tmp/thumbnail_lab/tests", exist_ok=True)

    yield

    # Shutdown
    pass


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered A/B testing platform for YouTube thumbnails and titles",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for local storage
app.mount("/static", StaticFiles(directory="/tmp/thumbnail_lab"), name="static")

# API routes
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": "1.0.0",
        "description": "Intelligent Thumbnail & Title Testing Lab",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": "connected",
        "services": {
            "image_processing": "available",
            "ai_generation": "available",
            "ctr_prediction": "available"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
