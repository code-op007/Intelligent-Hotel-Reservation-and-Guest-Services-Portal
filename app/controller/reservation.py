from typing import Optional

from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.reservation import (
    ReservationCreate,
    ReservationRead,
    ReservationUpdate,
)
from app.service.reservation import ReservationService


class ReservationController:
    def __init__(self, service: ReservationService):
        self.service = service

    def create(self, data: ReservationCreate) -> ReservationRead:
        return self.service.create(data)

    def get_by_id(self, res_id: int) -> ReservationRead:
        return self.service.get_by_id(res_id)

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[ReservationRead]:
        return self.service.get_all(page=page, page_size=page_size, q=q)

    def update(self, res_id: int, data: ReservationUpdate) -> ReservationRead:
        return self.service.update(res_id, data)

    def delete(self, res_id: int) -> DeleteResponse:
        return self.service.delete(res_id)

    def delete_all(self) -> DeleteResponse:
        return self.service.delete_all()
