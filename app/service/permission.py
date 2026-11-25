import math
from typing import Optional

from app.exceptions import EntityNotFoundError
from app.repository.permission import PermissionRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.permission import (
    PermissionCreate,
    PermissionRead,
    PermissionUpdate,
)


class PermissionService:
    def __init__(self, repo: PermissionRepository):
        self.repo = repo

    def create(self, data: PermissionCreate) -> PermissionRead:
        return self.repo.create(data)

    def get_by_id(self, perm_id: int) -> PermissionRead:
        perm = self.repo.get_by_id(perm_id)
        if perm is None:
            raise EntityNotFoundError(f"Permission with id {perm_id} not found.")
        return perm

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[PermissionRead]:
        items, total = self.repo.get_all_paginated(page=page, page_size=page_size, q=q)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return PaginatedResponse[PermissionRead](
            items=items,
            total=total,
            page=page,
            total_pages=total_pages,
        )

    def update(self, perm_id: int, data: PermissionUpdate) -> PermissionRead:
        perm = self.repo.update(perm_id, data)
        if perm is None:
            raise EntityNotFoundError(f"Permission with id {perm_id} not found.")
        return perm

    def delete(self, perm_id: int) -> DeleteResponse:
        success = self.repo.delete(perm_id)
        if not success:
            raise EntityNotFoundError(f"Permission with id {perm_id} not found.")
        return DeleteResponse(
            message=f"Permission {perm_id} deleted successfully.",
            id=perm_id,
        )

    def delete_all(self) -> DeleteResponse:
        count = self.repo.delete_all()
        return DeleteResponse(
            message="All permissions deleted successfully.",
            deleted_count=count,
        )
