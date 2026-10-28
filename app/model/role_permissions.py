from sqlalchemy import Column, ForeignKey
from sqlalchemy.dialects.mysql import INTEGER

from app.database import Base


class RolePermission(Base):
    """Association junction table linking roles and permissions in a Many-to-Many

    relationship with cascading deletes.
    """

    __tablename__ = "role_permissions"
    __table_args__ = {  # noqa: RUF012
        "mysql_engine": "InnoDB",
        "mysql_charset": "utf8mb4",
    }

    role_id = Column(
        INTEGER(unsigned=True),
        ForeignKey("roles.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
        comment="Composite primary key & foreign key referencing roles.id",
    )
    permission_id = Column(
        INTEGER(unsigned=True),
        ForeignKey("permissions.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
        comment="Composite primary key & foreign key referencing permissions.id",
    )
