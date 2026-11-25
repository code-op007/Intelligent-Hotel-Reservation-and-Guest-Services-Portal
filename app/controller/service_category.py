from typing import Optional

from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.service_category import (
    ServiceCategoryCreate,
    ServiceCategoryRead,
    ServiceCategoryUpdate,
)
from app.service.service_category import ServiceCategoryService


class ServiceCategoryController:
    def __init__(self, service: ServiceCategoryService):
        self.service = service

    def create(self, data: ServiceCategoryCreate) -> ServiceCategoryRead:
        return self.service.create(data)

    def get_by_id(self, sc_id: int) -> ServiceCategoryRead:
        return self.service.get_by_id(sc_id)

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[ServiceCategoryRead]:
        return self.service.get_all(page=page, page_size=page_size, q=q)

    def update(self, sc_id: int, data: ServiceCategoryUpdate) -> ServiceCategoryRead:
        return self.service.update(sc_id, data)

    def delete(self, sc_id: int) -> DeleteResponse:
        return self.service.delete(sc_id)

    def delete_all(self) -> DeleteResponse:
        return self.service.delete_all()
