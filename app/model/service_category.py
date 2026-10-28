from sqlalchemy import Column
from sqlalchemy.dialects.mysql import INTEGER, VARCHAR
from sqlalchemy.orm import relationship

from app.database import Base


class ServiceCategory(Base):
    """Service classification category (e.g., housekeeping, maintenance,

    laundry) for operational tickets.
    """

    __tablename__ = "service_categories"
    __table_args__ = {  # noqa: RUF012
        "mysql_engine": "InnoDB",
        "mysql_charset": "utf8mb4",
    }

    id = Column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key: unique surrogate service category identifier",
    )
    name = Column(
        VARCHAR(50),
        nullable=False,
        unique=True,
        comment="Unique service category name (e.g. housekeeping, maintenance, laundry)",
    )

    # Relationships
    # service_categories 1:N service_requests
    service_requests = relationship("ServiceRequest", back_populates="category")
