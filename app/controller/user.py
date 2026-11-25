from typing import Optional

from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.user import UserCreate, UserRead, UserUpdate
from app.service.user import UserService


class UserController:
    def __init__(self, service: UserService):
        self.service = service

    def create(self, data: UserCreate) -> UserRead:
        return self.service.create(data)

    def get_by_id(self, user_id: int) -> UserRead:
        return self.service.get_by_id(user_id)

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[UserRead]:
        return self.service.get_all(page=page, page_size=page_size, q=q)

    def update(self, user_id: int, data: UserUpdate) -> UserRead:
        return self.service.update(user_id, data)

    def delete(self, user_id: int) -> DeleteResponse:
        return self.service.delete(user_id)

    def delete_all(self) -> DeleteResponse:
        return self.service.delete_all()
