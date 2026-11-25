from typing import Optional
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import DuplicateEntryError, ForeignKeyConstraintViolationError
from app.model.room import Room
from app.schema.room import RoomCreate, RoomRead, RoomUpdate


class RoomRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: RoomCreate) -> RoomRead:
        room = Room(
            room_number=data.room_number,
            floor=data.floor,
            room_type_id=data.room_type_id,
            is_in_service=data.is_in_service,
        )
        self.db.add(room)
        try:
            self.db.commit()
            self.db.refresh(room)
            return RoomRead.model_validate(room)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError(f"Room number '{data.room_number}' already exists.") from exc
            if "foreign key" in err_msg or "1452" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Invalid room_type_id ({data.room_type_id}): room type does not exist."
                ) from exc
            raise

    def get_by_id(self, room_id: int) -> Optional[RoomRead]:
        room = self.db.query(Room).filter(Room.id == room_id).first()
        if room is None:
            return None
        return RoomRead.model_validate(room)

    def get_all_paginated(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> tuple[list[RoomRead], int]:
        query = self.db.query(Room)
        if q:
            term = f"%{q.strip()}%"
            query = query.filter(Room.room_number.ilike(term))
        total = query.count()
        rooms = query.order_by(Room.id.asc()).offset((page - 1) * page_size).limit(page_size).all()
        return [RoomRead.model_validate(r) for r in rooms], total

    def update(self, room_id: int, data: RoomUpdate) -> Optional[RoomRead]:
        room = self.db.query(Room).filter(Room.id == room_id).first()
        if room is None:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(room, key, value)
        try:
            self.db.commit()
            self.db.refresh(room)
            return RoomRead.model_validate(room)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError(f"Room number already exists.") from exc
            if "foreign key" in err_msg:
                raise ForeignKeyConstraintViolationError("Referenced room type does not exist.") from exc
            raise

    def delete(self, room_id: int) -> bool:
        room = self.db.query(Room).filter(Room.id == room_id).first()
        if room is None:
            return False
        try:
            self.db.delete(room)
            self.db.commit()
            return True
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Cannot delete Room (id={room_id}) because active reservations reference this room."
                ) from exc
            raise

    def delete_all(self) -> int:
        try:
            count = self.db.query(Room).delete(synchronize_session=False)
            self.db.commit()
            return count
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Cannot delete all rooms because some are referenced by active reservations."
                ) from exc
            raise
