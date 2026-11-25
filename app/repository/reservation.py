from typing import Optional
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import DuplicateEntryError, ForeignKeyConstraintViolationError
from app.model.reservation import Reservation
from app.schema.reservation import (
    ReservationCreate,
    ReservationRead,
    ReservationUpdate,
)


class ReservationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: ReservationCreate) -> ReservationRead:
        res = Reservation(
            booking_reference=data.booking_reference,
            guest_id=data.guest_id,
            room_id=data.room_id,
            check_in=data.check_in,
            check_out=data.check_out,
            rate_at_booking=data.rate_at_booking,
            status=data.status,
            created_by=data.created_by,
        )
        self.db.add(res)
        try:
            self.db.commit()
            self.db.refresh(res)
            return ReservationRead.model_validate(res)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError(
                    f"Booking reference '{data.booking_reference}' already exists."
                ) from exc
            if "foreign key" in err_msg or "1452" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Invalid foreign key reference: guest, room, or user does not exist."
                ) from exc
            raise

    def get_by_id(self, res_id: int) -> Optional[ReservationRead]:
        res = self.db.query(Reservation).filter(Reservation.id == res_id).first()
        if res is None:
            return None
        return ReservationRead.model_validate(res)

    def get_all_paginated(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> tuple[list[ReservationRead], int]:
        query = self.db.query(Reservation)
        if q:
            term = f"%{q.strip()}%"
            query = query.filter(
                or_(Reservation.booking_reference.ilike(term), Reservation.status.ilike(term))
            )
        total = query.count()
        results = query.order_by(Reservation.id.asc()).offset((page - 1) * page_size).limit(page_size).all()
        return [ReservationRead.model_validate(r) for r in results], total

    def update(self, res_id: int, data: ReservationUpdate) -> Optional[ReservationRead]:
        res = self.db.query(Reservation).filter(Reservation.id == res_id).first()
        if res is None:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(res, key, value)
        try:
            self.db.commit()
            self.db.refresh(res)
            return ReservationRead.model_validate(res)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg:
                raise ForeignKeyConstraintViolationError("Referenced guest or room does not exist.") from exc
            raise

    def delete(self, res_id: int) -> bool:
        res = self.db.query(Reservation).filter(Reservation.id == res_id).first()
        if res is None:
            return False
        try:
            self.db.delete(res)
            self.db.commit()
            return True
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Cannot delete Reservation (id={res_id}) because associated service requests reference it."
                ) from exc
            raise

    def delete_all(self) -> int:
        try:
            count = self.db.query(Reservation).delete(synchronize_session=False)
            self.db.commit()
            return count
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Cannot delete all reservations because some reservations have associated service requests."
                ) from exc
            raise
