from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class RoomTypeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=255)
    capacity: int = Field(..., gt=0, le=255)
    nightly_rate: Decimal = Field(..., ge=0, decimal_places=2)


class RoomTypeCreate(RoomTypeBase):
    pass


class RoomTypeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=255)
    capacity: Optional[int] = Field(None, gt=0, le=255)
    nightly_rate: Optional[Decimal] = Field(None, ge=0, decimal_places=2)


class RoomTypeRead(RoomTypeBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
