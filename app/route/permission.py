from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.controller.permission import PermissionController
from app.database import get_db
from app.repository.permission import PermissionRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.permission import (
    PermissionCreate,
    PermissionRead,
    PermissionUpdate,
)
from app.service.permission import PermissionService

router = APIRouter(prefix="/permissions", tags=["Permissions"])


def get_controller(db: Session = Depends(get_db)) -> PermissionController:
    repo = PermissionRepository(db)
    service = PermissionService(repo)
    return PermissionController(service)


@router.post("", response_model=PermissionRead, status_code=status.HTTP_201_CREATED)
def create_permission(
    data: PermissionCreate,
    controller: PermissionController = Depends(get_controller),
) -> PermissionRead:
    return controller.create(data)


@router.get("", response_model=PaginatedResponse[PermissionRead])
def list_permissions(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Real-time search keyword (code, description)"),
    controller: PermissionController = Depends(get_controller),
) -> PaginatedResponse[PermissionRead]:
    return controller.get_all(page=page, page_size=page_size, q=q)


@router.get("/{perm_id}", response_model=PermissionRead)
def get_permission(
    perm_id: int,
    controller: PermissionController = Depends(get_controller),
) -> PermissionRead:
    return controller.get_by_id(perm_id)


@router.put("/{perm_id}", response_model=PermissionRead)
def update_permission(
    perm_id: int,
    data: PermissionUpdate,
    controller: PermissionController = Depends(get_controller),
) -> PermissionRead:
    return controller.update(perm_id, data)


@router.delete("/{perm_id}", response_model=DeleteResponse)
def delete_permission(
    perm_id: int,
    controller: PermissionController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete(perm_id)


@router.delete("", response_model=DeleteResponse)
def delete_all_permissions(
    controller: PermissionController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete_all()
