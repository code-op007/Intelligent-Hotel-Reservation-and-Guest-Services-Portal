from typing import Optional
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import DuplicateEntryError, ForeignKeyConstraintViolationError
from app.model.room_type import RoomType
from app.schema.room_type import RoomTypeCreate, RoomTypeRead, RoomTypeUpdate


class RoomTypeRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: RoomTypeCreate) -> RoomTypeRead:
        rt = RoomType(
            name=data.name,
            description=data.description,
            capacity=data.capacity,
            nightly_rate=data.nightly_rate,
        )
        self.db.add(rt)
        try:
            self.db.commit()
            self.db.refresh(rt)
            return RoomTypeRead.model_validate(rt)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError(f"Room type '{data.name}' already exists.") from exc
            raise

    def get_by_id(self, rt_id: int) -> Optional[RoomTypeRead]:
        rt = self.db.query(RoomType).filter(RoomType.id == rt_id).first()
        if rt is None:
            return None
        return RoomTypeRead.model_validate(rt)

    def get_all_paginated(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> tuple[list[RoomTypeRead], int]:
        query = self.db.query(RoomType)
        if q:
            term = f"%{q.strip()}%"
            query = query.filter(or_(RoomType.name.ilike(term), RoomType.description.ilike(term)))
        total = query.count()
        rts = query.order_by(RoomType.id.asc()).offset((page - 1) * page_size).limit(page_size).all()
        return [RoomTypeRead.model_validate(r) for r in rts], total

    def update(self, rt_id: int, data: RoomTypeUpdate) -> Optional[RoomTypeRead]:
        rt = self.db.query(RoomType).filter(RoomType.id == rt_id).first()
        if rt is None:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(rt, key, value)
        try:
            self.db.commit()
            self.db.refresh(rt)
            return RoomTypeRead.model_validate(rt)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError("Room type name already exists.") from exc
            raise

    def delete(self, rt_id: int) -> bool:
        rt = self.db.query(RoomType).filter(RoomType.id == rt_id).first()
        if rt is None:
            return False
        try:
            self.db.delete(rt)
            self.db.commit()
            return True
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Cannot delete RoomType (id={rt_id}) because active rooms are classified under this type."
                ) from exc
            raise

    def delete_all(self) -> int:
        try:
            count = self.db.query(RoomType).delete(synchronize_session=False)
            self.db.commit()
            return count
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Cannot delete all room types because some types are referenced by existing rooms."
                ) from exc
            raise
