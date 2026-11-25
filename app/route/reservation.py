from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.controller.reservation import ReservationController
from app.database import get_db
from app.repository.reservation import ReservationRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.reservation import (
    ReservationCreate,
    ReservationRead,
    ReservationUpdate,
)
from app.service.reservation import ReservationService

router = APIRouter(prefix="/reservations", tags=["Reservations"])


def get_controller(db: Session = Depends(get_db)) -> ReservationController:
    repo = ReservationRepository(db)
    service = ReservationService(repo)
    return ReservationController(service)


@router.post("", response_model=ReservationRead, status_code=status.HTTP_201_CREATED)
def create_reservation(
    data: ReservationCreate,
    controller: ReservationController = Depends(get_controller),
) -> ReservationRead:
    return controller.create(data)


@router.get("", response_model=PaginatedResponse[ReservationRead])
def list_reservations(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Real-time search keyword (booking_reference, status)"),
    controller: ReservationController = Depends(get_controller),
) -> PaginatedResponse[ReservationRead]:
    return controller.get_all(page=page, page_size=page_size, q=q)


@router.get("/{res_id}", response_model=ReservationRead)
def get_reservation(
    res_id: int,
    controller: ReservationController = Depends(get_controller),
) -> ReservationRead:
    return controller.get_by_id(res_id)


@router.put("/{res_id}", response_model=ReservationRead)
def update_reservation(
    res_id: int,
    data: ReservationUpdate,
    controller: ReservationController = Depends(get_controller),
) -> ReservationRead:
    return controller.update(res_id, data)


@router.delete("/{res_id}", response_model=DeleteResponse)
def delete_reservation(
    res_id: int,
    controller: ReservationController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete(res_id)


@router.delete("", response_model=DeleteResponse)
def delete_all_reservations(
    controller: ReservationController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete_all()
