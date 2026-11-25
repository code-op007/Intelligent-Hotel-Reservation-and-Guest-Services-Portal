from typing import Optional
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import DuplicateEntryError, ForeignKeyConstraintViolationError
from app.model.role_permissions import RolePermission
from app.schema.role_permissions import (
    RolePermissionCreate,
    RolePermissionRead,
    RolePermissionUpdate,
)


class RolePermissionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: RolePermissionCreate) -> RolePermissionRead:
        rp = RolePermission(role_id=data.role_id, permission_id=data.permission_id)
        self.db.add(rp)
        try:
            self.db.commit()
            return RolePermissionRead.model_validate(rp)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError(
                    f"Role {data.role_id} already has permission {data.permission_id} assigned."
                ) from exc
            if "foreign key" in err_msg or "1452" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Invalid role_id ({data.role_id}) or permission_id ({data.permission_id}): referenced entity does not exist."
                ) from exc
            raise

    def get_by_id(self, role_id: int, permission_id: int) -> Optional[RolePermissionRead]:
        rp = (
            self.db.query(RolePermission)
            .filter(RolePermission.role_id == role_id, RolePermission.permission_id == permission_id)
            .first()
        )
        if rp is None:
            return None
        return RolePermissionRead.model_validate(rp)

    def get_all_paginated(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> tuple[list[RolePermissionRead], int]:
        query = self.db.query(RolePermission)
        if q and q.strip().isdigit():
            val = int(q.strip())
            query = query.filter(or_(RolePermission.role_id == val, RolePermission.permission_id == val))
        total = query.count()
        records = (
            query.order_by(RolePermission.role_id.asc(), RolePermission.permission_id.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return [RolePermissionRead.model_validate(r) for r in records], total

    def update(
        self, role_id: int, permission_id: int, data: RolePermissionUpdate
    ) -> Optional[RolePermissionRead]:
        rp = (
            self.db.query(RolePermission)
            .filter(RolePermission.role_id == role_id, RolePermission.permission_id == permission_id)
            .first()
        )
        if rp is None:
            return None
        if data.new_permission_id is not None and data.new_permission_id != permission_id:
            try:
                self.db.delete(rp)
                self.db.flush()
                new_rp = RolePermission(role_id=role_id, permission_id=data.new_permission_id)
                self.db.add(new_rp)
                self.db.commit()
                return RolePermissionRead.model_validate(new_rp)
            except IntegrityError as exc:
                self.db.rollback()
                err_msg = str(exc).lower()
                if "duplicate" in err_msg or "1062" in err_msg:
                    raise DuplicateEntryError(
                        f"Role {role_id} already has permission {data.new_permission_id} assigned."
                    ) from exc
                if "foreign key" in err_msg:
                    raise ForeignKeyConstraintViolationError(
                        f"Invalid permission_id ({data.new_permission_id}): permission does not exist."
                    ) from exc
                raise
        return RolePermissionRead.model_validate(rp)

    def delete(self, role_id: int, permission_id: int) -> bool:
        rp = (
            self.db.query(RolePermission)
            .filter(RolePermission.role_id == role_id, RolePermission.permission_id == permission_id)
            .first()
        )
        if rp is None:
            return False
        try:
            self.db.delete(rp)
            self.db.commit()
            return True
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Cannot delete role_permission ({role_id}, {permission_id}) due to foreign key restrictions."
                ) from exc
            raise

    def delete_all(self) -> int:
        try:
            count = self.db.query(RolePermission).delete(synchronize_session=False)
            self.db.commit()
            return count
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Cannot delete all role_permissions due to foreign key restrictions."
                ) from exc
            raise
