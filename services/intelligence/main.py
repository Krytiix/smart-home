from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from config import settings
from routers.household import router as household_router
from exceptions.provider import HouseholdUnavailableError

app = FastAPI(
    title=settings.app_name,
    description="Central intelligence service for Estate OS",
    version=settings.app_version
)

app.include_router(household_router)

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

@app.exception_handler(HouseholdUnavailableError)
async def household_unavailable_handler(
        request: Request,
        exc: HouseholdUnavailableError
):
    return JSONResponse(
        status_code = 503,
        content = {
            "error": {
                "code": exc.code,
                "message": str(exc)
            }
        }
    )