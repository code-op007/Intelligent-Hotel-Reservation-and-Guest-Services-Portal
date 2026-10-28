from sqlalchemy import CheckConstraint, Column, Date, ForeignKey, Index, func, text
from sqlalchemy.dialects.mysql import DATETIME, DECIMAL, INTEGER, VARCHAR
from sqlalchemy.orm import relationship

from app.database import Base


class Reservation(Base):
    """Reservation record capturing scheduled stay dates, locked rate snapshot

    at booking time, lifecycle status, and booking guest.
    """

    __tablename__ = "reservations"
    __table_args__ = (
        CheckConstraint(
            "status IN ('Pending', 'Confirmed', 'Checked-in', 'Checked-out', 'Cancelled')",
            name="chk_reservations_status",
        ),
        CheckConstraint(
            "check_out > check_in",
            name="chk_reservations_check_out_after_check_in",
        ),
        Index("idx_reservations_room_check_dates", "room_id", "check_in", "check_out"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
        },
    )

    id = Column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key: unique surrogate reservation identifier",
    )
    booking_reference = Column(
        VARCHAR(20),
        nullable=False,
        unique=True,
        comment="Customer-facing unique booking reference code (e.g. BK-2026-001)",
    )
    guest_id = Column(
        INTEGER(unsigned=True),
        ForeignKey("guests.id", ondelete="RESTRICT"),
        nullable=False,
        comment="Foreign key referencing guests.id with restrict on delete",
    )
    room_id = Column(
        INTEGER(unsigned=True),
        ForeignKey("rooms.id", ondelete="RESTRICT"),
        nullable=False,
        comment="Foreign key referencing rooms.id with restrict on delete",
    )
    check_in = Column(
        Date,
        nullable=False,
        comment="Scheduled check-in arrival date",
    )
    check_out = Column(
        Date,
        nullable=False,
        comment="Scheduled check-out departure date (must be after check_in)",
    )
    rate_at_booking = Column(
        DECIMAL(10, 2),
        nullable=False,
        comment="Locked monetary nightly price snapshot at the date of booking",
    )
    status = Column(
        VARCHAR(20),
        nullable=False,
        default="Pending",
        server_default="Pending",
        comment="Reservation lifecycle status: Pending, Confirmed, Checked-in, Checked-out, Cancelled",
    )
    created_by = Column(
        INTEGER(unsigned=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        comment="Foreign key referencing users.id (creator of the reservation) with restrict on delete",
    )
    created_at = Column(
        DATETIME,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Audit timestamp recording reservation creation",
    )
    updated_at = Column(
        DATETIME,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        onupdate=func.current_timestamp(),
        comment="Audit timestamp tracking last reservation modification",
    )

    # Relationships
    # guests 1:N reservations
    guest = relationship("Guest", back_populates="reservations")

    # rooms 1:N reservations
    room = relationship("Room", back_populates="reservations")

    # users 1:N reservations (as the creator)
    creator = relationship(
        "User",
        back_populates="created_reservations",
        foreign_keys=[created_by],
    )

    # reservations 1:N service_requests
    service_requests = relationship("ServiceRequest", back_populates="reservation")
