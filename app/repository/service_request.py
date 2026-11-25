from typing import Optional
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import DuplicateEntryError, ForeignKeyConstraintViolationError
from app.model.service_request import ServiceRequest
from app.schema.service_request import (
    ServiceRequestCreate,
    ServiceRequestRead,
    ServiceRequestUpdate,
)


class ServiceRequestRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: ServiceRequestCreate) -> ServiceRequestRead:
        sr = ServiceRequest(
            reservation_id=data.reservation_id,
            category_id=data.category_id,
            description=data.description,
            assigned_to=data.assigned_to,
            status=data.status,
        )
        self.db.add(sr)
        try:
            self.db.commit()
            self.db.refresh(sr)
            return ServiceRequestRead.model_validate(sr)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1452" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Invalid reservation_id, category_id, or assigned_to: referenced entity does not exist."
                ) from exc
            raise

    def get_by_id(self, sr_id: int) -> Optional[ServiceRequestRead]:
        sr = self.db.query(ServiceRequest).filter(ServiceRequest.id == sr_id).first()
        if sr is None:
            return None
        return ServiceRequestRead.model_validate(sr)

    def get_all_paginated(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> tuple[list[ServiceRequestRead], int]:
        query = self.db.query(ServiceRequest)
        if q:
            term = f"%{q.strip()}%"
            query = query.filter(
                or_(ServiceRequest.description.ilike(term), ServiceRequest.status.ilike(term))
            )
        total = query.count()
        reqs = query.order_by(ServiceRequest.id.asc()).offset((page - 1) * page_size).limit(page_size).all()
        return [ServiceRequestRead.model_validate(r) for r in reqs], total

    def update(self, sr_id: int, data: ServiceRequestUpdate) -> Optional[ServiceRequestRead]:
        sr = self.db.query(ServiceRequest).filter(ServiceRequest.id == sr_id).first()
        if sr is None:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(sr, key, value)
        try:
            self.db.commit()
            self.db.refresh(sr)
            return ServiceRequestRead.model_validate(sr)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Referenced category or staff user does not exist."
                ) from exc
            raise

    def delete(self, sr_id: int) -> bool:
        sr = self.db.query(ServiceRequest).filter(ServiceRequest.id == sr_id).first()
        if sr is None:
            return False
        try:
            self.db.delete(sr)
            self.db.commit()
            return True
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Cannot delete ServiceRequest (id={sr_id}) due to foreign key restrictions."
                ) from exc
            raise

    def delete_all(self) -> int:
        try:
            count = self.db.query(ServiceRequest).delete(synchronize_session=False)
            self.db.commit()
            return count
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Cannot delete all service requests due to foreign key restrictions."
                ) from exc
            raise
