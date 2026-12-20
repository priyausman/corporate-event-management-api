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
    

class RegistrationCreate(BaseModel):
    """Data required to register an attendee for an event."""

    attendee_name: str = Field(
        ..., min_length=1, max_length=100, examples=["Ayesha Khan"]
    )
    # EmailStr rejects anything that is not a valid email address
    attendee_email: EmailStr = Field(..., examples=["ayesha@acme.com"])

    @field_validator("attendee_name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        """Reject names that contain only spaces."""
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value

    @field_validator("attendee_email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        """Store emails in lowercase so A@x.com and a@x.com match."""
        return value.lower()


class RegistrationResponse(BaseModel):
    """Registration data returned by the API."""

    id: int
    event_id: int
    attendee_name: str
    attendee_email: str
    registered_at: datetime

    model_config = ConfigDict(from_attributes=True)
    

class UserCreate(BaseModel):
    """Data required to create a user account."""

    email: EmailStr = Field(..., examples=["ayesha@acme.com"])
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        """Store emails in lowercase so logins are not case sensitive."""
        return value.lower()


class UserResponse(BaseModel):
    """User data returned by the API (never includes the password)."""

    id: int
    email: str

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    """The access token returned after a successful login."""

    access_token: str
    token_type: str = "bearer"