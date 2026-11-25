from typing import Optional

from app.schema.audit_log import AuditLogCreate, AuditLogRead
from app.schema.common import PaginatedResponse
from app.service.audit_log import AuditLogService


class AuditLogController:
    """Controller layer for append-only audit trail logging.

    Per system design constraints, update, delete, and delete_all are strictly omitted.
    """

    def __init__(self, service: AuditLogService):
        self.service = service

    def create(self, data: AuditLogCreate) -> AuditLogRead:
        return self.service.create(data)

    def get_by_id(self, log_id: int) -> AuditLogRead:
        return self.service.get_by_id(log_id)

    def get_all(
        self, page: int = 1, page_size: int = 10, q: Optional[str] = None
    ) -> PaginatedResponse[AuditLogRead]:
        return self.service.get_all(page=page, page_size=page_size, q=q)
