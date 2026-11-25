from typing import Optional

from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.room import RoomCreate, RoomRead, RoomUpdate
from app.service.room import RoomService


class RoomController:
    def __init__(self, service: RoomService):
        self.service = service

    def create(self, data: RoomCreate) -> RoomRead:
        return self.service.create(data)

    def get_by_id(self, room_id: int) -> RoomRead:
        return self.service.get_by_id(room_id)

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[RoomRead]:
        return self.service.get_all(page=page, page_size=page_size, q=q)

    def update(self, room_id: int, data: RoomUpdate) -> RoomRead:
        return self.service.update(room_id, data)

    def delete(self, room_id: int) -> DeleteResponse:
        return self.service.delete(room_id)

    def delete_all(self) -> DeleteResponse:
        return self.service.delete_all()
