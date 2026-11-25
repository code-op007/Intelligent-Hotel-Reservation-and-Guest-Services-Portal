from typing import Optional

from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.room_type import (
    RoomTypeCreate,
    RoomTypeRead,
    RoomTypeUpdate,
)
from app.service.room_type import RoomTypeService


class RoomTypeController:
    def __init__(self, service: RoomTypeService):
        self.service = service

    def create(self, data: RoomTypeCreate) -> RoomTypeRead:
        return self.service.create(data)

    def get_by_id(self, rt_id: int) -> RoomTypeRead:
        return self.service.get_by_id(rt_id)

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[RoomTypeRead]:
        return self.service.get_all(page=page, page_size=page_size, q=q)

    def update(self, rt_id: int, data: RoomTypeUpdate) -> RoomTypeRead:
        return self.service.update(rt_id, data)

    def delete(self, rt_id: int) -> DeleteResponse:
        return self.service.delete(rt_id)

    def delete_all(self) -> DeleteResponse:
        return self.service.delete_all()
