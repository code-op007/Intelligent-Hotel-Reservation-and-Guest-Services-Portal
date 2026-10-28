from sqlalchemy import Column
from sqlalchemy.dialects.mysql import INTEGER, VARCHAR
from sqlalchemy.orm import relationship

from app.database import Base


class Permission(Base):
    """Fine-grained system authorization privilege assigned to roles

    (e.g., reservation.create, room.manage).
    """

    __tablename__ = "permissions"
    __table_args__ = {  # noqa: RUF012
        "mysql_engine": "InnoDB",
        "mysql_charset": "utf8mb4",
    }

    id = Column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key: unique surrogate permission identifier",
    )
    code = Column(
        VARCHAR(100),
        nullable=False,
        unique=True,
        comment="Unique machine-readable permission code (e.g. reservation.create)",
    )
    description = Column(
        VARCHAR(255),
        nullable=True,
        comment="Human-readable description of granted capability",
    )

    # Relationships
    # roles M:N permissions (via role_permissions)
    roles = relationship(
        "Role", secondary="role_permissions", back_populates="permissions"
    )
