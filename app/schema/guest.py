from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class GuestBase(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    phone: str = Field(..., min_length=1, max_length=20)
    address: Optional[str] = Field(None, max_length=255)


class GuestCreate(GuestBase):
    user_id: int = Field(..., gt=0)


class GuestUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, min_length=1, max_length=50)
    phone: Optional[str] = Field(None, min_length=1, max_length=20)
    address: Optional[str] = Field(None, max_length=255)


class GuestRead(GuestBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
