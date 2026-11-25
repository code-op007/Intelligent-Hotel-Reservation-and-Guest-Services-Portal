from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class ServiceCategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)


class ServiceCategoryCreate(ServiceCategoryBase):
    pass


class ServiceCategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=50)


class ServiceCategoryRead(ServiceCategoryBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
