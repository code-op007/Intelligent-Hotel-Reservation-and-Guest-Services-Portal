import math
from typing import Optional

from app.exceptions import EntityNotFoundError
from app.repository.room_type import RoomTypeRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.room_type import (
    RoomTypeCreate,
    RoomTypeRead,
    RoomTypeUpdate,
)


class RoomTypeService:
    def __init__(self, repo: RoomTypeRepository):
        self.repo = repo

    def create(self, data: RoomTypeCreate) -> RoomTypeRead:
        return self.repo.create(data)

    def get_by_id(self, rt_id: int) -> RoomTypeRead:
        rt = self.repo.get_by_id(rt_id)
        if rt is None:
            raise EntityNotFoundError(f"RoomType with id {rt_id} not found.")
        return rt

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[RoomTypeRead]:
        items, total = self.repo.get_all_paginated(page=page, page_size=page_size, q=q)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return PaginatedResponse[RoomTypeRead](
            items=items,
            total=total,
            page=page,
            total_pages=total_pages,
        )

    def update(self, rt_id: int, data: RoomTypeUpdate) -> RoomTypeRead:
        rt = self.repo.update(rt_id, data)
        if rt is None:
            raise EntityNotFoundError(f"RoomType with id {rt_id} not found.")
        return rt

    def delete(self, rt_id: int) -> DeleteResponse:
        success = self.repo.delete(rt_id)
        if not success:
            raise EntityNotFoundError(f"RoomType with id {rt_id} not found.")
        return DeleteResponse(
            message=f"RoomType {rt_id} deleted successfully.",
            id=rt_id,
        )

    def delete_all(self) -> DeleteResponse:
        count = self.repo.delete_all()
        return DeleteResponse(
            message="All room types deleted successfully.",
            deleted_count=count,
        )
