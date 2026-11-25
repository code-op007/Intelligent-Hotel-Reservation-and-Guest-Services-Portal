from datetime import date, datetime
from decimal import Decimal
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator

ReservationStatus = Literal["Pending", "Confirmed", "CheckedIn", "CheckedOut", "Cancelled"]


class ReservationBase(BaseModel):
    booking_reference: str = Field(..., min_length=1, max_length=20)
    guest_id: int = Field(..., gt=0)
    room_id: int = Field(..., gt=0)
    check_in: date
    check_out: date
    rate_at_booking: Decimal = Field(..., ge=0, decimal_places=2)
    status: ReservationStatus = "Pending"
    created_by: int = Field(..., gt=0)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.check_out <= self.check_in:
            raise ValueError("check_out must be strictly after check_in")
        return self


class ReservationCreate(ReservationBase):
    pass


class ReservationUpdate(BaseModel):
    guest_id: Optional[int] = Field(None, gt=0)
    room_id: Optional[int] = Field(None, gt=0)
    check_in: Optional[date] = None
    check_out: Optional[date] = None
    rate_at_booking: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    status: Optional[ReservationStatus] = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.check_in is not None and self.check_out is not None:
            if self.check_out <= self.check_in:
                raise ValueError("check_out must be strictly after check_in")
        return self


class ReservationRead(ReservationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
