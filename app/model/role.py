from sqlalchemy import Column
from sqlalchemy.dialects.mysql import INTEGER, VARCHAR
from sqlalchemy.orm import relationship

from app.database import Base


class Role(Base):
    """Role entity in the Role-Based Access Control (RBAC) hierarchy

    (e.g., guest, reception_staff, administrator).
    """

    __tablename__ = "roles"
    __table_args__ = {  # noqa: RUF012
        "mysql_engine": "InnoDB",
        "mysql_charset": "utf8mb4",
    }

    id = Column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key: unique surrogate role identifier",
    )
    name = Column(
        VARCHAR(50),
        nullable=False,
        unique=True,
        comment="Unique role name (e.g. guest, reception_staff, administrator)",
    )
    description = Column(
        VARCHAR(255),
        nullable=True,
        comment="Human-readable description of role duties and scope",
    )

    # Relationships
    # users M:N roles (via user_roles)
    users = relationship("User", secondary="user_roles", back_populates="roles")

    # roles M:N permissions (via role_permissions)
    permissions = relationship(
        "Permission", secondary="role_permissions", back_populates="roles"
    )
