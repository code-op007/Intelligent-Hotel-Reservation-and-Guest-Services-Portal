import math
from typing import Optional

from app.exceptions import EntityNotFoundError
from app.repository.room import RoomRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.room import RoomCreate, RoomRead, RoomUpdate


class RoomService:
    def __init__(self, repo: RoomRepository):
        self.repo = repo

    def create(self, data: RoomCreate) -> RoomRead:
        return self.repo.create(data)

    def get_by_id(self, room_id: int) -> RoomRead:
        room = self.repo.get_by_id(room_id)
        if room is None:
            raise EntityNotFoundError(f"Room with id {room_id} not found.")
        return room

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[RoomRead]:
        items, total = self.repo.get_all_paginated(page=page, page_size=page_size, q=q)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return PaginatedResponse[RoomRead](
            items=items,
            total=total,
            page=page,
            total_pages=total_pages,
        )

    def update(self, room_id: int, data: RoomUpdate) -> RoomRead:
        room = self.repo.update(room_id, data)
        if room is None:
            raise EntityNotFoundError(f"Room with id {room_id} not found.")
        return room

    def delete(self, room_id: int) -> DeleteResponse:
        success = self.repo.delete(room_id)
        if not success:
            raise EntityNotFoundError(f"Room with id {room_id} not found.")
        return DeleteResponse(
            message=f"Room {room_id} deleted successfully.",
            id=room_id,
        )

    def delete_all(self) -> DeleteResponse:
        count = self.repo.delete_all()
        return DeleteResponse(
            message="All rooms deleted successfully.",
            deleted_count=count,
        )
