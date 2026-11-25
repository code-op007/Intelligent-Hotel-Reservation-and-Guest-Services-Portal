import math
from typing import Optional

from app.exceptions import EntityNotFoundError
from app.repository.user import UserRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.user import UserCreate, UserRead, UserUpdate
from app.service.security import hash_password


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def create(self, data: UserCreate) -> UserRead:
        pwd_hash = hash_password(data.password)
        return self.repo.create(
            username=data.username,
            email=data.email,
            password_hash=pwd_hash,
            is_active=data.is_active,
        )

    def get_by_id(self, user_id: int) -> UserRead:
        user = self.repo.get_by_id(user_id)
        if user is None:
            raise EntityNotFoundError(f"User with id {user_id} not found.")
        return user

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[UserRead]:
        items, total = self.repo.get_all_paginated(page=page, page_size=page_size, q=q)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return PaginatedResponse[UserRead](
            items=items,
            total=total,
            page=page,
            total_pages=total_pages,
        )

    def update(self, user_id: int, data: UserUpdate) -> UserRead:
        update_data = data.model_dump(exclude_unset=True)
        if "password" in update_data and update_data["password"]:
            update_data["password_hash"] = hash_password(update_data.pop("password"))
        elif "password" in update_data:
            update_data.pop("password")
        user = self.repo.update(user_id, update_data)
        if user is None:
            raise EntityNotFoundError(f"User with id {user_id} not found.")
        return user

    def delete(self, user_id: int) -> DeleteResponse:
        success = self.repo.delete(user_id)
        if not success:
            raise EntityNotFoundError(f"User with id {user_id} not found.")
        return DeleteResponse(
            message=f"User {user_id} deleted successfully.",
            id=user_id,
        )

    def delete_all(self) -> DeleteResponse:
        count = self.repo.delete_all()
        return DeleteResponse(
            message=f"All users deleted successfully.",
            deleted_count=count,
        )
