from sqlalchemy import Column, ForeignKey, Index, func
from sqlalchemy.dialects.mysql import BIGINT, DATETIME, INTEGER, JSON, VARCHAR
from sqlalchemy.orm import relationship

from app.database import Base


class AuditLog(Base):
    """Append-only audit trail logging system actions (LOGIN, CREATE, UPDATE,

    DELETE, STATUS_CHANGE) with before-and-after JSON delta snapshots.
    Records are never modified or deleted.
    """

    __tablename__ = "audit_logs"
    __table_args__ = (
        Index("idx_audit_logs_entity", "entity_name", "entity_id"),
        Index("idx_audit_logs_user_id", "user_id"),
        Index("idx_audit_logs_created_at", "created_at"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
        },
    )

    id = Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key: high-capacity surrogate audit log identifier",
    )
    user_id = Column(
        INTEGER(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="Foreign key referencing users.id (actor who performed the action; set null on delete)",
    )
    action = Column(
        VARCHAR(30),
        nullable=False,
        comment="Action type: LOGIN, CREATE, UPDATE, DELETE, STATUS_CHANGE",
    )
    entity_name = Column(
        VARCHAR(50),
        nullable=False,
        comment="Name of affected database table (e.g. reservations, rooms)",
    )
    entity_id = Column(
        INTEGER(unsigned=True),
        nullable=True,
        comment="Primary key identifier of affected table record",
    )
    old_values = Column(
        JSON,
        nullable=True,
        comment="JSON snapshot of record values prior to mutation",
    )
    new_values = Column(
        JSON,
        nullable=True,
        comment="JSON snapshot of record values following mutation",
    )
    ip_address = Column(
        VARCHAR(45),
        nullable=True,
        comment="Originating client IP address (IPv4 or IPv6)",
    )
    created_at = Column(
        DATETIME,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Immutable audit timestamp recording event occurrence",
    )

    # Relationships
    # users 1:N audit_logs
    user = relationship(
        "User",
        back_populates="audit_logs",
        foreign_keys=[user_id],
    )
