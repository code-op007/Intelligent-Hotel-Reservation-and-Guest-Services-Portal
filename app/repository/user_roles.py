from typing import Optional
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import DuplicateEntryError, ForeignKeyConstraintViolationError
from app.model.user_roles import UserRole
from app.schema.user_roles import UserRoleCreate, UserRoleRead, UserRoleUpdate


class UserRoleRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: UserRoleCreate) -> UserRoleRead:
        user_role = UserRole(user_id=data.user_id, role_id=data.role_id)
        self.db.add(user_role)
        try:
            self.db.commit()
            return UserRoleRead.model_validate(user_role)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError(
                    f"User {data.user_id} already has role {data.role_id} assigned."
                ) from exc
            if "foreign key" in err_msg or "1452" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Invalid user_id ({data.user_id}) or role_id ({data.role_id}): referenced entity does not exist."
                ) from exc
            raise

    def get_by_id(self, user_id: int, role_id: int) -> Optional[UserRoleRead]:
        ur = (
            self.db.query(UserRole)
            .filter(UserRole.user_id == user_id, UserRole.role_id == role_id)
            .first()
        )
        if ur is None:
            return None
        return UserRoleRead.model_validate(ur)

    def get_all_paginated(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> tuple[list[UserRoleRead], int]:
        query = self.db.query(UserRole)
        if q and q.strip().isdigit():
            val = int(q.strip())
            query = query.filter(or_(UserRole.user_id == val, UserRole.role_id == val))
        total = query.count()
        records = (
            query.order_by(UserRole.user_id.asc(), UserRole.role_id.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return [UserRoleRead.model_validate(r) for r in records], total

    def update(
        self, user_id: int, role_id: int, data: UserRoleUpdate
    ) -> Optional[UserRoleRead]:
        ur = (
            self.db.query(UserRole)
            .filter(UserRole.user_id == user_id, UserRole.role_id == role_id)
            .first()
        )
        if ur is None:
            return None
        if data.new_role_id is not None and data.new_role_id != role_id:
            try:
                self.db.delete(ur)
                self.db.flush()
                new_ur = UserRole(user_id=user_id, role_id=data.new_role_id)
                self.db.add(new_ur)
                self.db.commit()
                return UserRoleRead.model_validate(new_ur)
            except IntegrityError as exc:
                self.db.rollback()
                err_msg = str(exc).lower()
                if "duplicate" in err_msg or "1062" in err_msg:
                    raise DuplicateEntryError(
                        f"User {user_id} already has role {data.new_role_id} assigned."
                    ) from exc
                if "foreign key" in err_msg:
                    raise ForeignKeyConstraintViolationError(
                        f"Invalid role_id ({data.new_role_id}): role does not exist."
                    ) from exc
                raise
        return UserRoleRead.model_validate(ur)

    def delete(self, user_id: int, role_id: int) -> bool:
        ur = (
            self.db.query(UserRole)
            .filter(UserRole.user_id == user_id, UserRole.role_id == role_id)
            .first()
        )
        if ur is None:
            return False
        try:
            self.db.delete(ur)
            self.db.commit()
            return True
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Cannot delete user_role ({user_id}, {role_id}) due to foreign key restrictions."
                ) from exc
            raise

    def delete_all(self) -> int:
        try:
            count = self.db.query(UserRole).delete(synchronize_session=False)
            self.db.commit()
            return count
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Cannot delete all user_roles due to foreign key restrictions."
                ) from exc
            raise
