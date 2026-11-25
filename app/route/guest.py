from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.controller.guest import GuestController
from app.database import get_db
from app.repository.guest import GuestRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.guest import GuestCreate, GuestRead, GuestUpdate
from app.service.guest import GuestService

router = APIRouter(prefix="/guests", tags=["Guests"])


def get_controller(db: Session = Depends(get_db)) -> GuestController:
    repo = GuestRepository(db)
    service = GuestService(repo)
    return GuestController(service)


@router.post("", response_model=GuestRead, status_code=status.HTTP_201_CREATED)
def create_guest(
    data: GuestCreate,
    controller: GuestController = Depends(get_controller),
) -> GuestRead:
    return controller.create(data)


@router.get("", response_model=PaginatedResponse[GuestRead])
def list_guests(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Real-time search keyword (name, phone, address)"),
    controller: GuestController = Depends(get_controller),
) -> PaginatedResponse[GuestRead]:
    return controller.get_all(page=page, page_size=page_size, q=q)


@router.get("/{guest_id}", response_model=GuestRead)
def get_guest(
    guest_id: int,
    controller: GuestController = Depends(get_controller),
) -> GuestRead:
    return controller.get_by_id(guest_id)


@router.put("/{guest_id}", response_model=GuestRead)
def update_guest(
    guest_id: int,
    data: GuestUpdate,
    controller: GuestController = Depends(get_controller),
) -> GuestRead:
    return controller.update(guest_id, data)


@router.delete("/{guest_id}", response_model=DeleteResponse)
def delete_guest(
    guest_id: int,
    controller: GuestController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete(guest_id)


@router.delete("", response_model=DeleteResponse)
def delete_all_guests(
    controller: GuestController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete_all()
