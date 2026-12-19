"""Pydantic schemas that validate request data and shape API responses."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class EventBase(BaseModel):
    """Fields shared by every event schema."""

    title: str = Field(
        ..., min_length=1, max_length=200, examples=["Python Workshop"]
    )
    description: str | None = Field(
        default=None, examples=["Hands-on introduction to Python"]
    )
    event_date: datetime = Field(..., examples=["2026-11-20T10:00:00"])
    location: str = Field(
        ..., min_length=1, max_length=200, examples=["Conference Room 3"]
    )
    # gt=0 means "greater than zero"
    max_capacity: int = Field(..., gt=0, examples=[30])

    @field_validator("title", "location")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        """Reject values that contain only spaces."""
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value


class EventCreate(EventBase):
    """Data required to create a new event."""


class EventUpdate(EventBase):
    """Data required to update an existing event."""


class EventResponse(EventBase):
    """Event data returned by the API (includes the database id)."""

    id: int

    # Lets Pydantic read data straight from a database model object
    model_config = ConfigDict(from_attributes=True)
    