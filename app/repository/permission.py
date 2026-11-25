from typing import Optional
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import DuplicateEntryError, ForeignKeyConstraintViolationError
from app.model.permission import Permission
from app.schema.permission import PermissionCreate, PermissionRead, PermissionUpdate


class PermissionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: PermissionCreate) -> PermissionRead:
        perm = Permission(code=data.code, description=data.description)
        self.db.add(perm)
        try:
            self.db.commit()
            self.db.refresh(perm)
            return PermissionRead.model_validate(perm)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError(f"Permission with code '{data.code}' already exists.") from exc
            raise

    def get_by_id(self, perm_id: int) -> Optional[PermissionRead]:
        perm = self.db.query(Permission).filter(Permission.id == perm_id).first()
        if perm is None:
            return None
        return PermissionRead.model_validate(perm)

    def get_all_paginated(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> tuple[list[PermissionRead], int]:
        query = self.db.query(Permission)
        if q:
            term = f"%{q.strip()}%"
            query = query.filter(or_(Permission.code.ilike(term), Permission.description.ilike(term)))
        total = query.count()
        perms = query.order_by(Permission.id.asc()).offset((page - 1) * page_size).limit(page_size).all()
        return [PermissionRead.model_validate(p) for p in perms], total

    def update(self, perm_id: int, data: PermissionUpdate) -> Optional[PermissionRead]:
        perm = self.db.query(Permission).filter(Permission.id == perm_id).first()
        if perm is None:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(perm, key, value)
        try:
            self.db.commit()
            self.db.refresh(perm)
            return PermissionRead.model_validate(perm)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError("Permission code already exists.") from exc
            raise

    def delete(self, perm_id: int) -> bool:
        perm = self.db.query(Permission).filter(Permission.id == perm_id).first()
        if perm is None:
            return False
        try:
            self.db.delete(perm)
            self.db.commit()
            return True
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Cannot delete Permission (id={perm_id}) because it is referenced by other records."
                ) from exc
            raise

    def delete_all(self) -> int:
        try:
            count = self.db.query(Permission).delete(synchronize_session=False)
            self.db.commit()
            return count
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Cannot delete all permissions because some are referenced by other records."
                ) from exc
            raise
