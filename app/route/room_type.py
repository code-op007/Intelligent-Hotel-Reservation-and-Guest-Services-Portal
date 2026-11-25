from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.controller.room_type import RoomTypeController
from app.database import get_db
from app.repository.room_type import RoomTypeRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.room_type import (
    RoomTypeCreate,
    RoomTypeRead,
    RoomTypeUpdate,
)
from app.service.room_type import RoomTypeService

router = APIRouter(prefix="/room-types", tags=["Room Types"])


def get_controller(db: Session = Depends(get_db)) -> RoomTypeController:
    repo = RoomTypeRepository(db)
    service = RoomTypeService(repo)
    return RoomTypeController(service)


@router.post("", response_model=RoomTypeRead, status_code=status.HTTP_201_CREATED)
def create_room_type(
    data: RoomTypeCreate,
    controller: RoomTypeController = Depends(get_controller),
) -> RoomTypeRead:
    return controller.create(data)


@router.get("", response_model=PaginatedResponse[RoomTypeRead])
def list_room_types(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Real-time search keyword (name, description)"),
    controller: RoomTypeController = Depends(get_controller),
) -> PaginatedResponse[RoomTypeRead]:
    return controller.get_all(page=page, page_size=page_size, q=q)


@router.get("/{rt_id}", response_model=RoomTypeRead)
def get_room_type(
    rt_id: int,
    controller: RoomTypeController = Depends(get_controller),
) -> RoomTypeRead:
    return controller.get_by_id(rt_id)


@router.put("/{rt_id}", response_model=RoomTypeRead)
def update_room_type(
    rt_id: int,
    data: RoomTypeUpdate,
    controller: RoomTypeController = Depends(get_controller),
) -> RoomTypeRead:
    return controller.update(rt_id, data)


@router.delete("/{rt_id}", response_model=DeleteResponse)
def delete_room_type(
    rt_id: int,
    controller: RoomTypeController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete(rt_id)


@router.delete("", response_model=DeleteResponse)
def delete_all_room_types(
    controller: RoomTypeController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete_all()
