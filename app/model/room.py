from sqlalchemy import Boolean, Column, ForeignKey, text
from sqlalchemy.dialects.mysql import INTEGER, TINYINT, VARCHAR
from sqlalchemy.orm import relationship

from app.database import Base


class Room(Base):
    """Physical hotel room inventory unit associated with a room type.

    Availability is not stored as a flag; it is calculated from reservations.
    """

    __tablename__ = "rooms"
    __table_args__ = {  # noqa: RUF012
        "mysql_engine": "InnoDB",
        "mysql_charset": "utf8mb4",
    }

    id = Column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key: unique surrogate room identifier",
    )
    room_number = Column(
        VARCHAR(10),
        nullable=False,
        unique=True,
        comment="Unique physical room door number (e.g. 101, 302B)",
    )
    floor = Column(
        TINYINT,
        nullable=True,
        comment="Building floor level where the room is situated",
    )
    room_type_id = Column(
        INTEGER(unsigned=True),
        ForeignKey("room_types.id", ondelete="RESTRICT"),
        nullable=False,
        comment="Foreign key referencing room_types.id with restrict on delete",
    )
    is_in_service = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("TRUE"),
        comment="Operational flag: true if available for guests, false if out of service",
    )

    # Relationships
    # room_types 1:N rooms
    room_type = relationship("RoomType", back_populates="rooms")

    # rooms 1:N reservations
    reservations = relationship("Reservation", back_populates="room")
