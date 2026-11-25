from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.controller.service_request import ServiceRequestController
from app.database import get_db
from app.repository.service_request import ServiceRequestRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.service_request import (
    ServiceRequestCreate,
    ServiceRequestRead,
    ServiceRequestUpdate,
)
from app.service.service_request import ServiceRequestService

router = APIRouter(prefix="/service-requests", tags=["Service Requests"])


def get_controller(db: Session = Depends(get_db)) -> ServiceRequestController:
    repo = ServiceRequestRepository(db)
    service = ServiceRequestService(repo)
    return ServiceRequestController(service)


@router.post("", response_model=ServiceRequestRead, status_code=status.HTTP_201_CREATED)
def create_service_request(
    data: ServiceRequestCreate,
    controller: ServiceRequestController = Depends(get_controller),
) -> ServiceRequestRead:
    return controller.create(data)


@router.get("", response_model=PaginatedResponse[ServiceRequestRead])
def list_service_requests(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Real-time search keyword (description, status)"),
    controller: ServiceRequestController = Depends(get_controller),
) -> PaginatedResponse[ServiceRequestRead]:
    return controller.get_all(page=page, page_size=page_size, q=q)


@router.get("/{sr_id}", response_model=ServiceRequestRead)
def get_service_request(
    sr_id: int,
    controller: ServiceRequestController = Depends(get_controller),
) -> ServiceRequestRead:
    return controller.get_by_id(sr_id)


@router.put("/{sr_id}", response_model=ServiceRequestRead)
def update_service_request(
    sr_id: int,
    data: ServiceRequestUpdate,
    controller: ServiceRequestController = Depends(get_controller),
) -> ServiceRequestRead:
    return controller.update(sr_id, data)


@router.delete("/{sr_id}", response_model=DeleteResponse)
def delete_service_request(
    sr_id: int,
    controller: ServiceRequestController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete(sr_id)


@router.delete("", response_model=DeleteResponse)
def delete_all_service_requests(
    controller: ServiceRequestController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete_all()
