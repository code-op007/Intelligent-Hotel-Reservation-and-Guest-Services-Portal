from typing import Optional

from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.role import RoleCreate, RoleRead, RoleUpdate
from app.service.role import RoleService


class RoleController:
    def __init__(self, service: RoleService):
        self.service = service

    def create(self, data: RoleCreate) -> RoleRead:
        return self.service.create(data)

    def get_by_id(self, role_id: int) -> RoleRead:
        return self.service.get_by_id(role_id)

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[RoleRead]:
        return self.service.get_all(page=page, page_size=page_size, q=q)

    def update(self, role_id: int, data: RoleUpdate) -> RoleRead:
        return self.service.update(role_id, data)

    def delete(self, role_id: int) -> DeleteResponse:
        return self.service.delete(role_id)

    def delete_all(self) -> DeleteResponse:
        return self.service.delete_all()
