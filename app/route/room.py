from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.controller.room import RoomController
from app.database import get_db
from app.repository.room import RoomRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.room import RoomCreate, RoomRead, RoomUpdate
from app.service.room import RoomService

router = APIRouter(prefix="/rooms", tags=["Rooms"])


def get_controller(db: Session = Depends(get_db)) -> RoomController:
    repo = RoomRepository(db)
    service = RoomService(repo)
    return RoomController(service)


@router.post("", response_model=RoomRead, status_code=status.HTTP_201_CREATED)
def create_room(
    data: RoomCreate,
    controller: RoomController = Depends(get_controller),
) -> RoomRead:
    return controller.create(data)


@router.get("", response_model=PaginatedResponse[RoomRead])
def list_rooms(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Real-time search keyword (room_number)"),
    controller: RoomController = Depends(get_controller),
) -> PaginatedResponse[RoomRead]:
    return controller.get_all(page=page, page_size=page_size, q=q)


@router.get("/{room_id}", response_model=RoomRead)
def get_room(
    room_id: int,
    controller: RoomController = Depends(get_controller),
) -> RoomRead:
    return controller.get_by_id(room_id)


@router.put("/{room_id}", response_model=RoomRead)
def update_room(
    room_id: int,
    data: RoomUpdate,
    controller: RoomController = Depends(get_controller),
) -> RoomRead:
    return controller.update(room_id, data)


@router.delete("/{room_id}", response_model=DeleteResponse)
def delete_room(
    room_id: int,
    controller: RoomController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete(room_id)


@router.delete("", response_model=DeleteResponse)
def delete_all_rooms(
    controller: RoomController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete_all()
