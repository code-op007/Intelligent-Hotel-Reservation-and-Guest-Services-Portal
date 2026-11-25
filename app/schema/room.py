from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class RoomBase(BaseModel):
    room_number: str = Field(..., min_length=1, max_length=10)
    floor: Optional[int] = Field(None, ge=-10, le=200)
    room_type_id: int = Field(..., gt=0)
    is_in_service: bool = True


class RoomCreate(RoomBase):
    pass


class RoomUpdate(BaseModel):
    room_number: Optional[str] = Field(None, min_length=1, max_length=10)
    floor: Optional[int] = Field(None, ge=-10, le=200)
    room_type_id: Optional[int] = Field(None, gt=0)
    is_in_service: Optional[bool] = None


class RoomRead(RoomBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
