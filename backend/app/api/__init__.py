from fastapi import APIRouter
from app.api.endpoints import auth, thumbnails, titles, tests, analytics, templates, predictions

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(thumbnails.router, prefix="/thumbnails", tags=["Thumbnails"])
api_router.include_router(titles.router, prefix="/titles", tags=["Titles"])
api_router.include_router(tests.router, prefix="/tests", tags=["A/B Tests"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(templates.router, prefix="/templates", tags=["Templates"])
api_router.include_router(predictions.router, prefix="/predictions", tags=["Predictions"])
