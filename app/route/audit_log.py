from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.controller.audit_log import AuditLogController
from app.database import get_db
from app.repository.audit_log import AuditLogRepository
from app.schema.audit_log import AuditLogCreate, AuditLogRead
from app.schema.common import PaginatedResponse
from app.service.audit_log import AuditLogService

router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])


def get_controller(db: Session = Depends(get_db)) -> AuditLogController:
    repo = AuditLogRepository(db)
    service = AuditLogService(repo)
    return AuditLogController(service)


@router.post("", response_model=AuditLogRead, status_code=status.HTTP_201_CREATED)
def create_audit_log(
    data: AuditLogCreate,
    controller: AuditLogController = Depends(get_controller),
) -> AuditLogRead:
    return controller.create(data)


@router.get("", response_model=PaginatedResponse[AuditLogRead])
def list_audit_logs(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Real-time search keyword (action, entity_name, ip_address)"),
    controller: AuditLogController = Depends(get_controller),
) -> PaginatedResponse[AuditLogRead]:
    return controller.get_all(page=page, page_size=page_size, q=q)


@router.get("/{log_id}", response_model=AuditLogRead)
def get_audit_log(
    log_id: int,
    controller: AuditLogController = Depends(get_controller),
) -> AuditLogRead:
    return controller.get_by_id(log_id)
