from typing import Optional

from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.role_permissions import (
    RolePermissionCreate,
    RolePermissionRead,
    RolePermissionUpdate,
)
from app.service.role_permissions import RolePermissionService


class RolePermissionController:
    def __init__(self, service: RolePermissionService):
        self.service = service

    def create(self, data: RolePermissionCreate) -> RolePermissionRead:
        return self.service.create(data)

    def get_by_id(self, role_id: int, permission_id: int) -> RolePermissionRead:
        return self.service.get_by_id(role_id, permission_id)

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[RolePermissionRead]:
        return self.service.get_all(page=page, page_size=page_size, q=q)

    def update(
        self, role_id: int, permission_id: int, data: RolePermissionUpdate
    ) -> RolePermissionRead:
        return self.service.update(role_id, permission_id, data)

    def delete(self, role_id: int, permission_id: int) -> DeleteResponse:
        return self.service.delete(role_id, permission_id)

    def delete_all(self) -> DeleteResponse:
        return self.service.delete_all()
