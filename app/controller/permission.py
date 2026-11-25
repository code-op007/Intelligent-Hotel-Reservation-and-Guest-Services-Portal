from typing import Optional

from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.permission import (
    PermissionCreate,
    PermissionRead,
    PermissionUpdate,
)
from app.service.permission import PermissionService


class PermissionController:
    def __init__(self, service: PermissionService):
        self.service = service

    def create(self, data: PermissionCreate) -> PermissionRead:
        return self.service.create(data)

    def get_by_id(self, perm_id: int) -> PermissionRead:
        return self.service.get_by_id(perm_id)

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[PermissionRead]:
        return self.service.get_all(page=page, page_size=page_size, q=q)

    def update(self, perm_id: int, data: PermissionUpdate) -> PermissionRead:
        return self.service.update(perm_id, data)

    def delete(self, perm_id: int) -> DeleteResponse:
        return self.service.delete(perm_id)

    def delete_all(self) -> DeleteResponse:
        return self.service.delete_all()
