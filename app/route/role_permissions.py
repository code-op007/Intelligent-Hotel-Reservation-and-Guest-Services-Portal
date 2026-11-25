from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.controller.role_permissions import RolePermissionController
from app.database import get_db
from app.repository.role_permissions import RolePermissionRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.role_permissions import (
    RolePermissionCreate,
    RolePermissionRead,
    RolePermissionUpdate,
)
from app.service.role_permissions import RolePermissionService

router = APIRouter(prefix="/role-permissions", tags=["Role Permissions"])


def get_controller(db: Session = Depends(get_db)) -> RolePermissionController:
    repo = RolePermissionRepository(db)
    service = RolePermissionService(repo)
    return RolePermissionController(service)


@router.post("", response_model=RolePermissionRead, status_code=status.HTTP_201_CREATED)
def assign_role_permission(
    data: RolePermissionCreate,
    controller: RolePermissionController = Depends(get_controller),
) -> RolePermissionRead:
    return controller.create(data)


@router.get("", response_model=PaginatedResponse[RolePermissionRead])
def list_role_permissions(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Numeric role_id or permission_id filter"),
    controller: RolePermissionController = Depends(get_controller),
) -> PaginatedResponse[RolePermissionRead]:
    return controller.get_all(page=page, page_size=page_size, q=q)


@router.get("/{role_id}/{permission_id}", response_model=RolePermissionRead)
def get_role_permission(
    role_id: int,
    permission_id: int,
    controller: RolePermissionController = Depends(get_controller),
) -> RolePermissionRead:
    return controller.get_by_id(role_id, permission_id)


@router.put("/{role_id}/{permission_id}", response_model=RolePermissionRead)
def update_role_permission(
    role_id: int,
    permission_id: int,
    data: RolePermissionUpdate,
    controller: RolePermissionController = Depends(get_controller),
) -> RolePermissionRead:
    return controller.update(role_id, permission_id, data)


@router.delete("/{role_id}/{permission_id}", response_model=DeleteResponse)
def remove_role_permission(
    role_id: int,
    permission_id: int,
    controller: RolePermissionController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete(role_id, permission_id)


@router.delete("", response_model=DeleteResponse)
def remove_all_role_permissions(
    controller: RolePermissionController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete_all()
