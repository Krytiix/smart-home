from fastapi import APIRouter, HTTPException
from models.household import Household
from models.room import Room
from models.device import Device
from services.household_service import household_service
from models.provider_health import ProviderHealth

router = APIRouter(
    prefix = "/api/v1/household",
    tags = ["Household"]
)

@router.get("", response_model = Household)
def get_household():
    return household_service.get_household()

@router.get("/rooms", response_model = list[Room])
def get_rooms():
    return household_service.get_rooms()

@router.get("/devices", response_model = list[Device])
def get_devices():
    return household_service.get_devices()

@router.get("/devices/{device_id}", response_model=Device)
def get_device(device_id: str):
    device = household_service.get_device(device_id)

    if device is None:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    return device

@router.get("/rooms/{room_id}/devices", response_model = list[Device])
def get_room_devices(room_id: str):
    if household_service.get_room(room_id) is None:
        raise HTTPException(
            status_code = 404,
            detail = "Device not found"
        )
    return household_service.get_room_devices(room_id)

@router.get("/health", response_model = ProviderHealth)
def get_provider_health():
    return household_service.get_provider_health()