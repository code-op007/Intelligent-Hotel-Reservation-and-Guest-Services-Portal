from typing import Optional

from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.guest import GuestCreate, GuestRead, GuestUpdate
from app.service.guest import GuestService


class GuestController:
    def __init__(self, service: GuestService):
        self.service = service

    def create(self, data: GuestCreate) -> GuestRead:
        return self.service.create(data)

    def get_by_id(self, guest_id: int) -> GuestRead:
        return self.service.get_by_id(guest_id)

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[GuestRead]:
        return self.service.get_all(page=page, page_size=page_size, q=q)

    def update(self, guest_id: int, data: GuestUpdate) -> GuestRead:
        return self.service.update(guest_id, data)

    def delete(self, guest_id: int) -> DeleteResponse:
        return self.service.delete(guest_id)

    def delete_all(self) -> DeleteResponse:
        return self.service.delete_all()
