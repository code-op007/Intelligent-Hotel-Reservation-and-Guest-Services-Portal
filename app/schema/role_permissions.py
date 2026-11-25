from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class RolePermissionBase(BaseModel):
    role_id: int = Field(..., gt=0)
    permission_id: int = Field(..., gt=0)


class RolePermissionCreate(RolePermissionBase):
    pass


class RolePermissionUpdate(BaseModel):
    new_permission_id: Optional[int] = Field(None, gt=0)


class RolePermissionRead(RolePermissionBase):
    model_config = ConfigDict(from_attributes=True)
