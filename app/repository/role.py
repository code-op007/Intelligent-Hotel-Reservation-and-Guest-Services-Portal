from typing import Optional
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import DuplicateEntryError, ForeignKeyConstraintViolationError
from app.model.role import Role
from app.schema.role import RoleCreate, RoleRead, RoleUpdate


class RoleRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: RoleCreate) -> RoleRead:
        role = Role(name=data.name, description=data.description)
        self.db.add(role)
        try:
            self.db.commit()
            self.db.refresh(role)
            return RoleRead.model_validate(role)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError(f"Role '{data.name}' already exists.") from exc
            raise

    def get_by_id(self, role_id: int) -> Optional[RoleRead]:
        role = self.db.query(Role).filter(Role.id == role_id).first()
        if role is None:
            return None
        return RoleRead.model_validate(role)

    def get_all_paginated(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> tuple[list[RoleRead], int]:
        query = self.db.query(Role)
        if q:
            term = f"%{q.strip()}%"
            query = query.filter(or_(Role.name.ilike(term), Role.description.ilike(term)))
        total = query.count()
        roles = query.order_by(Role.id.asc()).offset((page - 1) * page_size).limit(page_size).all()
        return [RoleRead.model_validate(r) for r in roles], total

    def update(self, role_id: int, data: RoleUpdate) -> Optional[RoleRead]:
        role = self.db.query(Role).filter(Role.id == role_id).first()
        if role is None:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(role, key, value)
        try:
            self.db.commit()
            self.db.refresh(role)
            return RoleRead.model_validate(role)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError(f"Role name already exists.") from exc
            raise

    def delete(self, role_id: int) -> bool:
        role = self.db.query(Role).filter(Role.id == role_id).first()
        if role is None:
            return False
        try:
            self.db.delete(role)
            self.db.commit()
            return True
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Cannot delete Role (id={role_id}) because it is referenced by other records."
                ) from exc
            raise

    def delete_all(self) -> int:
        try:
            count = self.db.query(Role).delete(synchronize_session=False)
            self.db.commit()
            return count
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Cannot delete all roles because some are referenced by other records (foreign key restriction)."
                ) from exc
            raise
