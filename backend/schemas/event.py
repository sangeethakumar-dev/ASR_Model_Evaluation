
from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict, field_validator


class EventCreate(BaseModel):
    """Schema for registering a new function/event."""

    model_config = ConfigDict(str_strip_whitespace=True)

    event_name: str = Field(
        ...,
        min_length=2,
        max_length=150,
        description="Name of the function"
    )

    event_type: str = Field(
        ...,
        description="Marriage, Birthday, Reception, etc."
    )

    event_date: date

    venue: str = Field(
        ...,
        min_length=2,
        max_length=200
    )

    host_name: str = Field(
        ...,
        min_length=2,
        max_length=100
    )

    contact_number: Optional[str] = None

    @field_validator("event_type")
    @classmethod
    def validate_event_type(cls, value):
        allowed_types = {
            "marriage",
            "birthday",
            "reception",
            "engagement",
            "housewarming",
            "other"
        }

        if value.lower() not in allowed_types:
            raise ValueError("Invalid event type")

        return value.title()


class EventResponse(BaseModel):
    """Schema for returning event information."""

    id: str
    event_name: str
    event_type: str
    event_date: date
    venue: str
    host_name: str
    contact_number: Optional[str] = None
