from typing import Optional
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import DuplicateEntryError, ForeignKeyConstraintViolationError
from app.model.guest import Guest
from app.schema.guest import GuestCreate, GuestRead, GuestUpdate


class GuestRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: GuestCreate) -> GuestRead:
        guest = Guest(
            user_id=data.user_id,
            first_name=data.first_name,
            last_name=data.last_name,
            phone=data.phone,
            address=data.address,
        )
        self.db.add(guest)
        try:
            self.db.commit()
            self.db.refresh(guest)
            return GuestRead.model_validate(guest)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError(
                    f"A guest profile already exists for user_id {data.user_id}."
                ) from exc
            if "foreign key" in err_msg or "1452" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Invalid user_id ({data.user_id}): user account does not exist."
                ) from exc
            raise

    def get_by_id(self, guest_id: int) -> Optional[GuestRead]:
        guest = self.db.query(Guest).filter(Guest.id == guest_id).first()
        if guest is None:
            return None
        return GuestRead.model_validate(guest)

    def get_all_paginated(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> tuple[list[GuestRead], int]:
        query = self.db.query(Guest)
        if q:
            term = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    Guest.first_name.ilike(term),
                    Guest.last_name.ilike(term),
                    Guest.phone.ilike(term),
                    Guest.address.ilike(term),
                )
            )
        total = query.count()
        guests = query.order_by(Guest.id.asc()).offset((page - 1) * page_size).limit(page_size).all()
        return [GuestRead.model_validate(g) for g in guests], total

    def update(self, guest_id: int, data: GuestUpdate) -> Optional[GuestRead]:
        guest = self.db.query(Guest).filter(Guest.id == guest_id).first()
        if guest is None:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(guest, key, value)
        try:
            self.db.commit()
            self.db.refresh(guest)
            return GuestRead.model_validate(guest)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError("Guest update violates a uniqueness constraint.") from exc
            raise

    def delete(self, guest_id: int) -> bool:
        guest = self.db.query(Guest).filter(Guest.id == guest_id).first()
        if guest is None:
            return False
        try:
            self.db.delete(guest)
            self.db.commit()
            return True
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Cannot delete Guest (id={guest_id}) because active reservations reference this guest profile."
                ) from exc
            raise

    def delete_all(self) -> int:
        try:
            count = self.db.query(Guest).delete(synchronize_session=False)
            self.db.commit()
            return count
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Cannot delete all guests because some guest profiles are referenced by active reservations."
                ) from exc
            raise
