from sqlalchemy import CheckConstraint, Column
from sqlalchemy.dialects.mysql import DECIMAL, INTEGER, TINYINT, VARCHAR
from sqlalchemy.orm import relationship

from app.database import Base


class RoomType(Base):
    """Room type classification defining room categories, baseline nightly rates,

    and maximum guest capacities.
    """

    __tablename__ = "room_types"
    __table_args__ = (
        CheckConstraint("capacity > 0", name="chk_room_types_capacity"),
        CheckConstraint("nightly_rate >= 0", name="chk_room_types_nightly_rate"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
        },
    )

    id = Column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key: unique surrogate room type identifier",
    )
    name = Column(
        VARCHAR(50),
        nullable=False,
        unique=True,
        comment="Unique room category name (e.g. Deluxe Suite, Standard King)",
    )
    description = Column(
        VARCHAR(255),
        nullable=True,
        comment="Narrative describing room features, views, and amenities",
    )
    capacity = Column(
        TINYINT(unsigned=True),
        nullable=False,
        comment="Maximum guest capacity (must be greater than 0)",
    )
    nightly_rate = Column(
        DECIMAL(10, 2),
        nullable=False,
        comment="Baseline daily rate in currency units (must be non-negative)",
    )

    # Relationships
    # room_types 1:N rooms
    rooms = relationship("Room", back_populates="room_type")
