
import re
from typing import Optional

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator
)


class MoiEntryCreate(BaseModel):
    """Schema for a single Moi contribution."""

    model_config = ConfigDict(str_strip_whitespace=True)

    event_id: str = Field(
        ...,
        description="MongoDB ID of the registered event"
    )

    name: str = Field(
        ...,
        min_length=2,
        max_length=100
    )

    place: Optional[str] = Field(
        default=None,
        max_length=150
    )

    amount: Optional[float] = Field(
        default=None,
        ge=0,
        description="Money contribution in INR"
    )

    gift: Optional[str] = Field(
        default=None,
        max_length=200,
        description="Gift details if provided"
    )

    nickname: Optional[str] = Field(
        default=None,
        max_length=100
    )

    relation: Optional[str] = Field(
        default=None,
        max_length=100
    )

    image_path: Optional[str] = None

    transcription: Optional[str] = None

    stt_model: Optional[str] = None

    @field_validator("event_id")
    @classmethod
    def validate_event_id(cls, value):
        if not re.fullmatch(r"[a-fA-F0-9]{24}", value):
            raise ValueError("Invalid MongoDB event ID")

        return value

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if not value.strip():
            raise ValueError("Name cannot be empty")

        return value

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value):
        if value is not None and value < 0:
            raise ValueError("Amount cannot be negative")

        return value


class MoiEntryResponse(BaseModel):
    """Schema for returning saved Moi details."""

    id: str
    event_id: str
    name: str
    place: Optional[str] = None
    amount: Optional[float] = None
    gift: Optional[str] = None
    nickname: Optional[str] = None
    relation: Optional[str] = None
    image_path: Optional[str] = None
    transcription: Optional[str] = None
    stt_model: Optional[str] = None
