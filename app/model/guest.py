from sqlalchemy import Column, ForeignKey, func, text
from sqlalchemy.dialects.mysql import DATETIME, INTEGER, VARCHAR
from sqlalchemy.orm import relationship

from app.database import Base


class Guest(Base):
    """Guest profile entity containing contact and address information for users

    registered as hotel guests (strict 1:1 relationship with users).
    """

    __tablename__ = "guests"
    __table_args__ = {  # noqa: RUF012
        "mysql_engine": "InnoDB",
        "mysql_charset": "utf8mb4",
    }

    id = Column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key: unique surrogate guest identifier",
    )
    user_id = Column(
        INTEGER(unsigned=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        unique=True,
        comment="Foreign key referencing users.id: unique 1:1 link with restrict on delete",
    )
    first_name = Column(
        VARCHAR(50),
        nullable=False,
        comment="Guest legal given name",
    )
    last_name = Column(
        VARCHAR(50),
        nullable=False,
        comment="Guest legal family surname",
    )
    phone = Column(
        VARCHAR(20),
        nullable=False,
        comment="Guest primary contact telephone number",
    )
    address = Column(
        VARCHAR(255),
        nullable=True,
        comment="Guest residential or billing street address",
    )
    created_at = Column(
        DATETIME,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Audit timestamp recording guest profile creation",
    )
    updated_at = Column(
        DATETIME,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        onupdate=func.current_timestamp(),
        comment="Audit timestamp tracking last guest profile modification",
    )

    # Relationships
    # users 1:1 guests
    user = relationship("User", back_populates="guest")

    # guests 1:N reservations
    reservations = relationship("Reservation", back_populates="guest")
