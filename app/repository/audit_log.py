from typing import Optional
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import ForeignKeyConstraintViolationError
from app.model.audit_log import AuditLog
from app.schema.audit_log import AuditLogCreate, AuditLogRead


class AuditLogRepository:
    """Repository for append-only audit trail logging.

    Per system design constraints, update, delete, and delete_all are strictly omitted.
    """

    def __init__(self, db: Session):
        self.db = db

    def create(self, data: AuditLogCreate) -> AuditLogRead:
        log = AuditLog(
            user_id=data.user_id,
            action=data.action,
            entity_name=data.entity_name,
            entity_id=data.entity_id,
            old_values=data.old_values,
            new_values=data.new_values,
            ip_address=data.ip_address,
        )
        self.db.add(log)
        try:
            self.db.commit()
            self.db.refresh(log)
            return AuditLogRead.model_validate(log)
        except IntegrityError as exc:
            self.db.rollback()
            err_msg = str(exc).lower()
            if "foreign key" in err_msg or "1452" in err_msg:
                raise ForeignKeyConstraintViolationError(
                    f"Invalid user_id ({data.user_id}): user account does not exist."
                ) from exc
            raise

    def get_by_id(self, log_id: int) -> Optional[AuditLogRead]:
        log = self.db.query(AuditLog).filter(AuditLog.id == log_id).first()
        if log is None:
            return None
        return AuditLogRead.model_validate(log)

    def get_all_paginated(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> tuple[list[AuditLogRead], int]:
        query = self.db.query(AuditLog)
        if q:
            term = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    AuditLog.action.ilike(term),
                    AuditLog.entity_name.ilike(term),
                    AuditLog.ip_address.ilike(term),
                )
            )
        total = query.count()
        logs = query.order_by(AuditLog.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return [AuditLogRead.model_validate(l) for l in logs], total
