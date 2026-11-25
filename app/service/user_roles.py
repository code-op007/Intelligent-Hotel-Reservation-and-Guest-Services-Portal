import math
from typing import Optional

from app.exceptions import EntityNotFoundError
from app.repository.user_roles import UserRoleRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.user_roles import UserRoleCreate, UserRoleRead, UserRoleUpdate


class UserRoleService:
    def __init__(self, repo: UserRoleRepository):
        self.repo = repo

    def create(self, data: UserRoleCreate) -> UserRoleRead:
        return self.repo.create(data)

    def get_by_id(self, user_id: int, role_id: int) -> UserRoleRead:
        ur = self.repo.get_by_id(user_id, role_id)
        if ur is None:
            raise EntityNotFoundError(
                f"UserRole association for user_id {user_id} and role_id {role_id} not found."
            )
        return ur

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[UserRoleRead]:
        items, total = self.repo.get_all_paginated(page=page, page_size=page_size, q=q)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return PaginatedResponse[UserRoleRead](
            items=items,
            total=total,
            page=page,
            total_pages=total_pages,
        )

    def update(self, user_id: int, role_id: int, data: UserRoleUpdate) -> UserRoleRead:
        ur = self.repo.update(user_id, role_id, data)
        if ur is None:
            raise EntityNotFoundError(
                f"UserRole association for user_id {user_id} and role_id {role_id} not found."
            )
        return ur

    def delete(self, user_id: int, role_id: int) -> DeleteResponse:
        success = self.repo.delete(user_id, role_id)
        if not success:
            raise EntityNotFoundError(
                f"UserRole association for user_id {user_id} and role_id {role_id} not found."
            )
        return DeleteResponse(
            message=f"UserRole association ({user_id}, {role_id}) deleted successfully."
        )

    def delete_all(self) -> DeleteResponse:
        count = self.repo.delete_all()
        return DeleteResponse(
            message="All user_roles associations deleted successfully.",
            deleted_count=count,
        )
