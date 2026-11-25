from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.controller.service_category import ServiceCategoryController
from app.database import get_db
from app.repository.service_category import ServiceCategoryRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.service_category import (
    ServiceCategoryCreate,
    ServiceCategoryRead,
    ServiceCategoryUpdate,
)
from app.service.service_category import ServiceCategoryService

router = APIRouter(prefix="/service-categories", tags=["Service Categories"])


def get_controller(db: Session = Depends(get_db)) -> ServiceCategoryController:
    repo = ServiceCategoryRepository(db)
    service = ServiceCategoryService(repo)
    return ServiceCategoryController(service)


@router.post("", response_model=ServiceCategoryRead, status_code=status.HTTP_201_CREATED)
def create_service_category(
    data: ServiceCategoryCreate,
    controller: ServiceCategoryController = Depends(get_controller),
) -> ServiceCategoryRead:
    return controller.create(data)


@router.get("", response_model=PaginatedResponse[ServiceCategoryRead])
def list_service_categories(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Real-time search keyword (name)"),
    controller: ServiceCategoryController = Depends(get_controller),
) -> PaginatedResponse[ServiceCategoryRead]:
    return controller.get_all(page=page, page_size=page_size, q=q)


@router.get("/{sc_id}", response_model=ServiceCategoryRead)
def get_service_category(
    sc_id: int,
    controller: ServiceCategoryController = Depends(get_controller),
) -> ServiceCategoryRead:
    return controller.get_by_id(sc_id)


@router.put("/{sc_id}", response_model=ServiceCategoryRead)
def update_service_category(
    sc_id: int,
    data: ServiceCategoryUpdate,
    controller: ServiceCategoryController = Depends(get_controller),
) -> ServiceCategoryRead:
    return controller.update(sc_id, data)


@router.delete("/{sc_id}", response_model=DeleteResponse)
def delete_service_category(
    sc_id: int,
    controller: ServiceCategoryController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete(sc_id)


@router.delete("", response_model=DeleteResponse)
def delete_all_service_categories(
    controller: ServiceCategoryController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete_all()
