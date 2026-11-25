import math
from typing import Optional

from app.exceptions import EntityNotFoundError
from app.repository.role import RoleRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.role import RoleCreate, RoleRead, RoleUpdate


class RoleService:
    def __init__(self, repo: RoleRepository):
        self.repo = repo

    def create(self, data: RoleCreate) -> RoleRead:
        return self.repo.create(data)

    def get_by_id(self, role_id: int) -> RoleRead:
        role = self.repo.get_by_id(role_id)
        if role is None:
            raise EntityNotFoundError(f"Role with id {role_id} not found.")
        return role

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[RoleRead]:
        items, total = self.repo.get_all_paginated(page=page, page_size=page_size, q=q)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return PaginatedResponse[RoleRead](
            items=items,
            total=total,
            page=page,
            total_pages=total_pages,
        )

    def update(self, role_id: int, data: RoleUpdate) -> RoleRead:
        role = self.repo.update(role_id, data)
        if role is None:
            raise EntityNotFoundError(f"Role with id {role_id} not found.")
        return role

    def delete(self, role_id: int) -> DeleteResponse:
        success = self.repo.delete(role_id)
        if not success:
            raise EntityNotFoundError(f"Role with id {role_id} not found.")
        return DeleteResponse(
            message=f"Role {role_id} deleted successfully.",
            id=role_id,
        )

    def delete_all(self) -> DeleteResponse:
        count = self.repo.delete_all()
        return DeleteResponse(
            message="All roles deleted successfully.",
            deleted_count=count,
        )
