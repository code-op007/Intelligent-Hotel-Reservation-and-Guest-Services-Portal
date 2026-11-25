from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, ConfigDict, Field


class AuditLogBase(BaseModel):
    user_id: Optional[int] = Field(None, gt=0)
    action: str = Field(..., min_length=1, max_length=30)
    entity_name: str = Field(..., min_length=1, max_length=50)
    entity_id: Optional[int] = Field(None, gt=0)
    old_values: Optional[Any] = None
    new_values: Optional[Any] = None
    ip_address: Optional[str] = Field(None, max_length=45)


class AuditLogCreate(AuditLogBase):
    pass


class AuditLogRead(AuditLogBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
