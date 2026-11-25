import math
from typing import Optional

from app.exceptions import EntityNotFoundError
from app.repository.audit_log import AuditLogRepository
from app.schema.audit_log import AuditLogCreate, AuditLogRead
from app.schema.common import PaginatedResponse


class AuditLogService:
    """Service layer for append-only audit trail logging.

    Per system design constraints, update, delete, and delete_all are strictly omitted.
    """

    def __init__(self, repo: AuditLogRepository):
        self.repo = repo

    def create(self, data: AuditLogCreate) -> AuditLogRead:
        return self.repo.create(data)

    def get_by_id(self, log_id: int) -> AuditLogRead:
        log = self.repo.get_by_id(log_id)
        if log is None:
            raise EntityNotFoundError(f"AuditLog with id {log_id} not found.")
        return log

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[AuditLogRead]:
        items, total = self.repo.get_all_paginated(page=page, page_size=page_size, q=q)
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return PaginatedResponse[AuditLogRead](
            items=items,
            total=total,
            page=page,
            total_pages=total_pages,
        )
