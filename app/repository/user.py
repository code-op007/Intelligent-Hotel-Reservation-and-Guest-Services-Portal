from typing import Optional
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import DuplicateEntryError, ForeignKeyConstraintViolationError
from app.model.user import User
from app.schema.user import UserRead


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, username: str, email: str, password_hash: str, is_active: bool = True) -> UserRead:
        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            is_active=is_active,
        )
        self.db.add(user)
        try:
            self.db.commit()
            self.db.refresh(user)
            return UserRead.model_validate(user)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError("A user with this username or email already exists.") from exc
            raise

    def get_by_id(self, user_id: int) -> Optional[UserRead]:
        user = self.db.query(User).filter(User.id == user_id).first()
        if user is None:
            return None
        return UserRead.model_validate(user)

    def get_all_paginated(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> tuple[list[UserRead], int]:
        query = self.db.query(User)
        if q:
            term = f"%{q.strip()}%"
            query = query.filter(or_(User.username.ilike(term), User.email.ilike(term)))
        total = query.count()
        users = query.order_by(User.id.asc()).offset((page - 1) * page_size).limit(page_size).all()
        return [UserRead.model_validate(u) for u in users], total

    def update(self, user_id: int, update_data: dict) -> Optional[UserRead]:
        user = self.db.query(User).filter(User.id == user_id).first()
        if user is None:
            return None
        for key, value in update_data.items():
            if value is not None and hasattr(user, key):
                setattr(user, key, value)
        try:
            self.db.commit()
            self.db.refresh(user)
            return UserRead.model_validate(user)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "duplicate" in err_msg or "1062" in err_msg:
                raise DuplicateEntryError("A user with this username or email already exists.") from exc
            raise

    def delete(self, user_id: int) -> bool:
        user = self.db.query(User).filter(User.id == user_id).first()
        if user is None:
            return False
        try:
            self.db.delete(user)
            self.db.commit()
            return True
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Cannot delete User (id={user_id}) because it is referenced by active records (e.g. guests, reservations, or audit logs)."
                ) from exc
            raise

    def delete_all(self) -> int:
        try:
            count = self.db.query(User).delete(synchronize_session=False)
            self.db.commit()
            return count
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1451" in err_msg or "restrict" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    "Cannot delete all users because some users are referenced by active records (foreign key restriction)."
                ) from exc
            raise
