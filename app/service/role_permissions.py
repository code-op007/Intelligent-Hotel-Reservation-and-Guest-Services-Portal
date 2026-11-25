import math
from typing import Optional

from app.exceptions import EntityNotFoundError
from app.repository.role_permissions import RolePermissionRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.role_permissions import (
    RolePermissionCreate,
    RolePermissionRead,
    RolePermissionUpdate,
)


class RolePermissionService:
    def __init__(self, repo: RolePermissionRepository):
        self.repo = repo

    def create(self, data: RolePermissionCreate) -> RolePermissionRead:
        return self.repo.create(data)

    def get_by_id(self, role_id: int, permission_id: int) -> RolePermissionRead:
        rp = self.repo.get_by_id(role_id, permission_id)
        if rp is None:
            raise EntityNotFoundError(
                f"RolePermission association for role_id {role_id} and permission_id {permission_id} not found."
            )
        return rp

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[RolePermissionRead]:
        items, total = self.repo.get_all_paginated(page=page, page_size=page_size, q=q)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return PaginatedResponse[RolePermissionRead](
            items=items,
            total=total,
            page=page,
            total_pages=total_pages,
        )

    def update(
        self, role_id: int, permission_id: int, data: RolePermissionUpdate
    ) -> RolePermissionRead:
        rp = self.repo.update(role_id, permission_id, data)
        if rp is None:
            raise EntityNotFoundError(
                f"RolePermission association for role_id {role_id} and permission_id {permission_id} not found."
            )
        return rp

    def delete(self, role_id: int, permission_id: int) -> DeleteResponse:
        success = self.repo.delete(role_id, permission_id)
        if not success:
            raise EntityNotFoundError(
                f"RolePermission association for role_id {role_id} and permission_id {permission_id} not found."
            )
        return DeleteResponse(
            message=f"RolePermission association ({role_id}, {permission_id}) deleted successfully."
        )

    def delete_all(self) -> DeleteResponse:
        count = self.repo.delete_all()
        return DeleteResponse(
            message="All role_permissions associations deleted successfully.",
            deleted_count=count,
        )
