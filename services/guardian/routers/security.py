from fastapi import APIRouter
from models.security import SecurityStatus
from services.security_service import security_service

router = APIRouter(
    prefix = "/api/v1/security",
    tags = ["Security"]
)

@router.get("/status", response_model = SecurityStatus)
def get_security_status():
    return security_service.get_status()