from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field

ServiceRequestStatus = Literal["Submitted", "Assigned", "In Progress", "Completed"]


class ServiceRequestBase(BaseModel):
    reservation_id: int = Field(..., gt=0)
    category_id: int = Field(..., gt=0)
    description: str = Field(..., min_length=1)
    assigned_to: Optional[int] = Field(None, gt=0)
    status: ServiceRequestStatus = "Submitted"


class ServiceRequestCreate(ServiceRequestBase):
    pass


class ServiceRequestUpdate(BaseModel):
    category_id: Optional[int] = Field(None, gt=0)
    description: Optional[str] = Field(None, min_length=1)
    assigned_to: Optional[int] = Field(None, gt=0)
    status: Optional[ServiceRequestStatus] = None
    completed_at: Optional[datetime] = None


class ServiceRequestRead(ServiceRequestBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None
