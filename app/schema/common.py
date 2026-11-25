from typing import Generic, List, Optional, TypeVar
from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard paginated envelope returned for all list and search endpoints."""

    model_config = ConfigDict(from_attributes=True)

    items: List[T]
    total: int
    page: int
    total_pages: int


class DeleteResponse(BaseModel):
    """Standard response envelope returned after single or bulk delete operations."""

    message: str
    id: Optional[int] = None
    deleted_count: Optional[int] = None
