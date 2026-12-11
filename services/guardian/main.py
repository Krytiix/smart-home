from fastapi import FastAPI
from config import settings
from routers.security import router as security_router
from routers.policies import router as policies_router
from routers.actions import router as actions_router
from routers.risk import router as risk_router
from routers.decisions import router as decisions_router

app = FastAPI(
    title = settings.app_name,
    version = settings.app_version,
    description = (
        "Independent security and authorisation "
        "service for ESTATE OS"
    )
)

app.include_router(security_router)
app.include_router(policies_router)
app.include_router(actions_router)
app.include_router(risk_router)
app.include_router(decisions_router)

@app.get("/")
def root():
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env
    }

@app.get("/health")
def health():
    return {
        "service": "guardian",
        "status": "healthy"
    }