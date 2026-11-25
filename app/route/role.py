from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.controller.role import RoleController
from app.database import get_db
from app.repository.role import RoleRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.role import RoleCreate, RoleRead, RoleUpdate
from app.service.role import RoleService

router = APIRouter(prefix="/roles", tags=["Roles"])


def get_controller(db: Session = Depends(get_db)) -> RoleController:
    repo = RoleRepository(db)
    service = RoleService(repo)
    return RoleController(service)


@router.post("", response_model=RoleRead, status_code=status.HTTP_201_CREATED)
def create_role(
    data: RoleCreate,
    controller: RoleController = Depends(get_controller),
) -> RoleRead:
    return controller.create(data)


@router.get("", response_model=PaginatedResponse[RoleRead])
def list_roles(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Real-time search keyword (name, description)"),
    controller: RoleController = Depends(get_controller),
) -> PaginatedResponse[RoleRead]:
    return controller.get_all(page=page, page_size=page_size, q=q)


@router.get("/{role_id}", response_model=RoleRead)
def get_role(
    role_id: int,
    controller: RoleController = Depends(get_controller),
) -> RoleRead:
    return controller.get_by_id(role_id)


@router.put("/{role_id}", response_model=RoleRead)
def update_role(
    role_id: int,
    data: RoleUpdate,
    controller: RoleController = Depends(get_controller),
) -> RoleRead:
    return controller.update(role_id, data)


@router.delete("/{role_id}", response_model=DeleteResponse)
def delete_role(
    role_id: int,
    controller: RoleController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete(role_id)


@router.delete("", response_model=DeleteResponse)
def delete_all_roles(
    controller: RoleController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete_all()
