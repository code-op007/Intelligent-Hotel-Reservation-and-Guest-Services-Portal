from typing import Optional
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import DuplicateEntryError, ForeignKeyConstraintViolationError
from app.model.service_category import ServiceCategory
from app.schema.service_category import (
    ServiceCategoryCreate,
    ServiceCategoryRead,
    ServiceCategoryUpdate,
)


class ServiceCategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: ServiceCategoryCreate) -> ServiceCategoryRead:
        sc = ServiceCategory(name=data.name)
        self.db.add(sc)
        try:
            self.db.commit()
            self.db.refresh(sc)
            return ServiceCategoryRead.model_validate(sc)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError(f"Service category '{data.name}' already exists.") from exc
            raise

    def get_by_id(self, sc_id: int) -> Optional[ServiceCategoryRead]:
        sc = self.db.query(ServiceCategory).filter(ServiceCategory.id == sc_id).first()
        if sc is None:
            return None
        return ServiceCategoryRead.model_validate(sc)

    def get_all_paginated(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> tuple[list[ServiceCategoryRead], int]:
        query = self.db.query(ServiceCategory)
        if q:
            term = f"%{q.strip()}%"
            query = query.filter(ServiceCategory.name.ilike(term))
        total = query.count()
        cats = query.order_by(ServiceCategory.id.asc()).offset((page - 1) * page_size).limit(page_size).all()
        return [ServiceCategoryRead.model_validate(c) for c in cats], total

    def update(self, sc_id: int, data: ServiceCategoryUpdate) -> Optional[ServiceCategoryRead]:
        sc = self.db.query(ServiceCategory).filter(ServiceCategory.id == sc_id).first()
        if sc is None:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(sc, key, value)
        try:
            self.db.commit()
            self.db.refresh(sc)
            return ServiceCategoryRead.model_validate(sc)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError("Service category name already exists.") from exc
            raise

    def delete(self, sc_id: int) -> bool:
        sc = self.db.query(ServiceCategory).filter(ServiceCategory.id == sc_id).first()
        if sc is None:
            return False
        try:
            self.db.delete(sc)
            self.db.commit()
            return True
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Cannot delete ServiceCategory (id={sc_id}) because active service requests are assigned to it."
                ) from exc
            raise

    def delete_all(self) -> int:
        try:
            count = self.db.query(ServiceCategory).delete(synchronize_session=False)
            self.db.commit()
            return count
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Cannot delete all service categories because some are referenced by active service requests."
                ) from exc
            raise
