from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.controller.user import UserController
from app.database import get_db
from app.repository.user import UserRepository
from app.schema.common import DeleteResponse, PaginatedResponse
from app.schema.user import UserCreate, UserRead, UserUpdate
from app.service.user import UserService

router = APIRouter(prefix="/users", tags=["Users"])


def get_controller(db: Session = Depends(get_db)) -> UserController:
    repo = UserRepository(db)
    service = UserService(repo)
    return UserController(service)


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(
    data: UserCreate,
    controller: UserController = Depends(get_controller),
) -> UserRead:
    return controller.create(data)


@router.get("", response_model=PaginatedResponse[UserRead])
def list_users(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Real-time search keyword (username, email)"),
    controller: UserController = Depends(get_controller),
) -> PaginatedResponse[UserRead]:
    return controller.get_all(page=page, page_size=page_size, q=q)


@router.get("/{user_id}", response_model=UserRead)
def get_user(
    user_id: int,
    controller: UserController = Depends(get_controller),
) -> UserRead:
    return controller.get_by_id(user_id)


@router.put("/{user_id}", response_model=UserRead)
def update_user(
    user_id: int,
    data: UserUpdate,
    controller: UserController = Depends(get_controller),
) -> UserRead:
    return controller.update(user_id, data)


@router.delete("/{user_id}", response_model=DeleteResponse)
def delete_user(
    user_id: int,
    controller: UserController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete(user_id)


@router.delete("", response_model=DeleteResponse)
def delete_all_users(
    controller: UserController = Depends(get_controller),
) -> DeleteResponse:
    return controller.delete_all()
