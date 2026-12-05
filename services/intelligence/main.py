from fastapi import FastAPI
from config import settings

app = FastAPI(
    title=settings.app_name,
    description="Central intelligence service for Estate OS",
    version=settings.app_version
)

@app.get("/")
def root():
    return {
        "system": "Estate OS",
        "service": settings.app_name,
        "version": settings.app_version
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "estate-intelligence"
    }