from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class UserRoleBase(BaseModel):
    user_id: int = Field(..., gt=0)
    role_id: int = Field(..., gt=0)


class UserRoleCreate(UserRoleBase):
    pass


class UserRoleUpdate(BaseModel):
    new_role_id: Optional[int] = Field(None, gt=0)


class UserRoleRead(UserRoleBase):
    model_config = ConfigDict(from_attributes=True)
