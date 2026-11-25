import math
from typing import Optional

from app.exceptions import EntityNotFoundError
from app.repository.service_request import ServiceRequestRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.service_request import (
    ServiceRequestCreate,
    ServiceRequestRead,
    ServiceRequestUpdate,
)


class ServiceRequestService:
    def __init__(self, repo: ServiceRequestRepository):
        self.repo = repo

    def create(self, data: ServiceRequestCreate) -> ServiceRequestRead:
        return self.repo.create(data)

    def get_by_id(self, sr_id: int) -> ServiceRequestRead:
        sr = self.repo.get_by_id(sr_id)
        if sr is None:
            raise EntityNotFoundError(f"ServiceRequest with id {sr_id} not found.")
        return sr

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[ServiceRequestRead]:
        items, total = self.repo.get_all_paginated(page=page, page_size=page_size, q=q)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return PaginatedResponse[ServiceRequestRead](
            items=items,
            total=total,
            page=page,
            total_pages=total_pages,
        )

    def update(self, sr_id: int, data: ServiceRequestUpdate) -> ServiceRequestRead:
        sr = self.repo.update(sr_id, data)
        if sr is None:
            raise EntityNotFoundError(f"ServiceRequest with id {sr_id} not found.")
        return sr

    def delete(self, sr_id: int) -> DeleteResponse:
        success = self.repo.delete(sr_id)
        if not success:
            raise EntityNotFoundError(f"ServiceRequest with id {sr_id} not found.")
        return DeleteResponse(
            message=f"ServiceRequest {sr_id} deleted successfully.",
            id=sr_id,
        )

    def delete_all(self) -> DeleteResponse:
        count = self.repo.delete_all()
        return DeleteResponse(
            message="All service requests deleted successfully.",
            deleted_count=count,
        )
