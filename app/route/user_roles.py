from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.controller.user_roles import UserRoleController
from app.database import get_db
from app.repository.user_roles import UserRoleRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.user_roles import UserRoleCreate, UserRoleRead, UserRoleUpdate
from app.service.user_roles import UserRoleService

router = APIRouter(prefix="/user-roles", tags=["User Roles"])


def get_controller(db: Session = Depends(get_db)) -> UserRoleController:
    repo = UserRoleRepository(db)
    service = UserRoleService(repo)
    return UserRoleController(service)


@router.post("", response_model=UserRoleRead, status_code=status.HTTP_201_CREATED)
def assign_user_role(
    data: UserRoleCreate,
    controller: UserRoleController = Depends(get_controller),
) -> UserRoleRead:
    return controller.create(data)


@router.get("", response_model=PaginatedResponse[UserRoleRead])
def list_user_roles(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Numeric user_id or role_id filter"),
    controller: UserRoleController = Depends(get_controller),
) -> PaginatedResponse[UserRoleRead]:
    return controller.get_all(page=page, page_size=page_size, q=q)


@router.get("/{user_id}/{role_id}", response_model=UserRoleRead)
def get_user_role(
    user_id: int,
    role_id: int,
    controller: UserRoleController = Depends(get_controller),
) -> UserRoleRead:
    return controller.get_by_id(user_id, role_id)


@router.put("/{user_id}/{role_id}", response_model=UserRoleRead)
def update_user_role(
    user_id: int,
    role_id: int,
    data: UserRoleUpdate,
    controller: UserRoleController = Depends(get_controller),
) -> UserRoleRead:
    return controller.update(user_id, role_id, data)


@router.delete("/{user_id}/{role_id}", response_model=DeleteResponse)
def remove_user_role(
    user_id: int,
    role_id: int,
    controller: UserRoleController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete(user_id, role_id)


@router.delete("", response_model=DeleteResponse)
def remove_all_user_roles(
    controller: UserRoleController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete_all()
