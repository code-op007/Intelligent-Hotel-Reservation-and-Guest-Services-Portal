from sqlalchemy import CheckConstraint, Column, ForeignKey, Text, func, text
from sqlalchemy.dialects.mysql import DATETIME, INTEGER, VARCHAR
from sqlalchemy.orm import relationship

from app.database import Base


class ServiceRequest(Base):
    """Operational guest service ticket associated with a reservation

    (e.g., extra towels, plumbing maintenance, dry cleaning).
    """

    __tablename__ = "service_requests"
    __table_args__ = (
        CheckConstraint(
            "status IN ('Submitted', 'Assigned', 'In Progress', 'Completed')",
            name="chk_service_requests_status",
        ),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
        },
    )

    id = Column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key: unique surrogate service request identifier",
    )
    reservation_id = Column(
        INTEGER(unsigned=True),
        ForeignKey("reservations.id", ondelete="RESTRICT"),
        nullable=False,
        comment="Foreign key referencing reservations.id with restrict on delete",
    )
    category_id = Column(
        INTEGER(unsigned=True),
        ForeignKey("service_categories.id", ondelete="RESTRICT"),
        nullable=False,
        comment="Foreign key referencing service_categories.id with restrict on delete",
    )
    description = Column(
        Text,
        nullable=False,
        comment="Detailed textual description of the guest service request",
    )
    assigned_to = Column(
        INTEGER(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="Foreign key referencing users.id (assigned staff member; set null on delete)",
    )
    status = Column(
        VARCHAR(20),
        nullable=False,
        default="Submitted",
        server_default="Submitted",
        comment="Workflow status: Submitted, Assigned, In Progress, Completed",
    )
    created_at = Column(
        DATETIME,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Audit timestamp recording ticket submission",
    )
    updated_at = Column(
        DATETIME,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        onupdate=func.current_timestamp(),
        comment="Audit timestamp tracking last status or field modification",
    )
    completed_at = Column(
        DATETIME,
        nullable=True,
        comment="Timestamp when service request was marked Completed",
    )

    # Relationships
    # reservations 1:N service_requests
    reservation = relationship("Reservation", back_populates="service_requests")

    # service_categories 1:N service_requests
    category = relationship("ServiceCategory", back_populates="service_requests")

    # users 1:N service_requests (as assigned staff)
    assigned_staff = relationship(
        "User",
        back_populates="assigned_service_requests",
        foreign_keys=[assigned_to],
    )
