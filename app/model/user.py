from sqlalchemy import Boolean, Column, func, text
from sqlalchemy.dialects.mysql import DATETIME, INTEGER, VARCHAR
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    """Core user account model representing staff, administrators, and guest accounts

    used for authentication and access control across the portal.
    """

    __tablename__ = "users"
    __table_args__ = {  # noqa: RUF012
        "mysql_engine": "InnoDB",
        "mysql_charset": "utf8mb4",
    }

    id = Column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key: unique surrogate user identifier",
    )
    username = Column(
        VARCHAR(50),
        nullable=False,
        unique=True,
        comment="Unique handle used for account login",
    )
    email = Column(
        VARCHAR(100),
        nullable=False,
        unique=True,
        comment="Unique user email address for notifications and login",
    )
    password_hash = Column(
        VARCHAR(255),
        nullable=False,
        comment="Cryptographic hash of the user password",
    )
    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("TRUE"),
        comment="Account status flag: active (true) or deactivated (false)",
    )
    last_login_at = Column(
        DATETIME,
        nullable=True,
        comment="Timestamp of most recent successful user login",
    )
    created_at = Column(
        DATETIME,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Audit timestamp recording account creation",
    )
    updated_at = Column(
        DATETIME,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        onupdate=func.current_timestamp(),
        comment="Audit timestamp tracking last account modification",
    )

    # Relationships
    # users M:N roles (via user_roles)
    roles = relationship("Role", secondary="user_roles", back_populates="users")

    # users 1:1 guests
    guest = relationship("Guest", back_populates="user", uselist=False)

    # users 1:N reservations (as the creator)
    created_reservations = relationship(
        "Reservation",
        back_populates="creator",
        foreign_keys="Reservation.created_by",
    )

    # users 1:N service_requests (as assigned staff)
    assigned_service_requests = relationship(
        "ServiceRequest",
        back_populates="assigned_staff",
        foreign_keys="ServiceRequest.assigned_to",
    )

    # users 1:N audit_logs
    audit_logs = relationship(
        "AuditLog",
        back_populates="user",
        foreign_keys="AuditLog.user_id",
    )
