from typing import Optional

from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.user_roles import UserRoleCreate, UserRoleRead, UserRoleUpdate
from app.service.user_roles import UserRoleService


class UserRoleController:
    def __init__(self, service: UserRoleService):
        self.service = service

    def create(self, data: UserRoleCreate) -> UserRoleRead:
        return self.service.create(data)

    def get_by_id(self, user_id: int, role_id: int) -> UserRoleRead:
        return self.service.get_by_id(user_id, role_id)

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[UserRoleRead]:
        return self.service.get_all(page=page, page_size=page_size, q=q)

    def update(self, user_id: int, role_id: int, data: UserRoleUpdate) -> UserRoleRead:
        return self.service.update(user_id, role_id, data)

    def delete(self, user_id: int, role_id: int) -> DeleteResponse:
        return self.service.delete(user_id, role_id)

    def delete_all(self) -> DeleteResponse:
        return self.service.delete_all()
