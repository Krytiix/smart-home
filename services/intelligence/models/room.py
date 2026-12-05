from pydantic import BaseModel

class Room(BaseModel):
    id: str
    name: str
    floor: int = 0
    occupied: bool | None = None