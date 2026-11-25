import math
from typing import Optional

from app.exceptions import EntityNotFoundError
from app.repository.service_category import ServiceCategoryRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.service_category import (
    ServiceCategoryCreate,
    ServiceCategoryRead,
    ServiceCategoryUpdate,
)


class ServiceCategoryService:
    def __init__(self, repo: ServiceCategoryRepository):
        self.repo = repo

    def create(self, data: ServiceCategoryCreate) -> ServiceCategoryRead:
        return self.repo.create(data)

    def get_by_id(self, sc_id: int) -> ServiceCategoryRead:
        sc = self.repo.get_by_id(sc_id)
        if sc is None:
            raise EntityNotFoundError(f"ServiceCategory with id {sc_id} not found.")
        return sc

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[ServiceCategoryRead]:
        items, total = self.repo.get_all_paginated(page=page, page_size=page_size, q=q)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return PaginatedResponse[ServiceCategoryRead](
            items=items,
            total=total,
            page=page,
            total_pages=total_pages,
        )

    def update(self, sc_id: int, data: ServiceCategoryUpdate) -> ServiceCategoryRead:
        sc = self.repo.update(sc_id, data)
        if sc is None:
            raise EntityNotFoundError(f"ServiceCategory with id {sc_id} not found.")
        return sc

    def delete(self, sc_id: int) -> DeleteResponse:
        success = self.repo.delete(sc_id)
        if not success:
            raise EntityNotFoundError(f"ServiceCategory with id {sc_id} not found.")
        return DeleteResponse(
            message=f"ServiceCategory {sc_id} deleted successfully.",
            id=sc_id,
        )

    def delete_all(self) -> DeleteResponse:
        count = self.repo.delete_all()
        return DeleteResponse(
            message="All service categories deleted successfully.",
            deleted_count=count,
        )
