import math
from typing import Optional

from app.exceptions import EntityNotFoundError
from app.repository.guest import GuestRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.guest import GuestCreate, GuestRead, GuestUpdate


class GuestService:
    def __init__(self, repo: GuestRepository):
        self.repo = repo

    def create(self, data: GuestCreate) -> GuestRead:
        return self.repo.create(data)

    def get_by_id(self, guest_id: int) -> GuestRead:
        guest = self.repo.get_by_id(guest_id)
        if guest is None:
            raise EntityNotFoundError(f"Guest with id {guest_id} not found.")
        return guest

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[GuestRead]:
        items, total = self.repo.get_all_paginated(page=page, page_size=page_size, q=q)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return PaginatedResponse[GuestRead](
            items=items,
            total=total,
            page=page,
            total_pages=total_pages,
        )

    def update(self, guest_id: int, data: GuestUpdate) -> GuestRead:
        guest = self.repo.update(guest_id, data)
        if guest is None:
            raise EntityNotFoundError(f"Guest with id {guest_id} not found.")
        return guest

    def delete(self, guest_id: int) -> DeleteResponse:
        success = self.repo.delete(guest_id)
        if not success:
            raise EntityNotFoundError(f"Guest with id {guest_id} not found.")
        return DeleteResponse(
            message=f"Guest {guest_id} deleted successfully.",
            id=guest_id,
        )

    def delete_all(self) -> DeleteResponse:
        count = self.repo.delete_all()
        return DeleteResponse(
            message="All guests deleted successfully.",
            deleted_count=count,
        )
