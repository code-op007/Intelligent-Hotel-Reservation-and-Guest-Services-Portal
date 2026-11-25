import math
from typing import Optional

from app.exceptions import EntityNotFoundError
from app.repository.reservation import ReservationRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.reservation import (
    ReservationCreate,
    ReservationRead,
    ReservationUpdate,
)


class ReservationService:
    def __init__(self, repo: ReservationRepository):
        self.repo = repo

    def create(self, data: ReservationCreate) -> ReservationRead:
        return self.repo.create(data)

    def get_by_id(self, res_id: int) -> ReservationRead:
        res = self.repo.get_by_id(res_id)
        if res is None:
            raise EntityNotFoundError(f"Reservation with id {res_id} not found.")
        return res

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[ReservationRead]:
        items, total = self.repo.get_all_paginated(page=page, page_size=page_size, q=q)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return PaginatedResponse[ReservationRead](
            items=items,
            total=total,
            page=page,
            total_pages=total_pages,
        )

    def update(self, res_id: int, data: ReservationUpdate) -> ReservationRead:
        res = self.repo.update(res_id, data)
        if res is None:
            raise EntityNotFoundError(f"Reservation with id {res_id} not found.")
        return res

    def delete(self, res_id: int) -> DeleteResponse:
        success = self.repo.delete(res_id)
        if not success:
            raise EntityNotFoundError(f"Reservation with id {res_id} not found.")
        return DeleteResponse(
            message=f"Reservation {res_id} deleted successfully.",
            id=res_id,
        )

    def delete_all(self) -> DeleteResponse:
        count = self.repo.delete_all()
        return DeleteResponse(
            message="All reservations deleted successfully.",
            deleted_count=count,
        )
