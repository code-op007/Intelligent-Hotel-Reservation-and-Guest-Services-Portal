from typing import Optional

from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.service_request import (
    ServiceRequestCreate,
    ServiceRequestRead,
    ServiceRequestUpdate,
)
from app.service.service_request import ServiceRequestService


class ServiceRequestController:
    def __init__(self, service: ServiceRequestService):
        self.service = service

    def create(self, data: ServiceRequestCreate) -> ServiceRequestRead:
        return self.service.create(data)

    def get_by_id(self, sr_id: int) -> ServiceRequestRead:
        return self.service.get_by_id(sr_id)

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[ServiceRequestRead]:
        return self.service.get_all(page=page, page_size=page_size, q=q)

    def update(self, sr_id: int, data: ServiceRequestUpdate) -> ServiceRequestRead:
        return self.service.update(sr_id, data)

    def delete(self, sr_id: int) -> DeleteResponse:
        return self.service.delete(sr_id)

    def delete_all(self) -> DeleteResponse:
        return self.service.delete_all()
