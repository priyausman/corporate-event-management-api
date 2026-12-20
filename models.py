"""SQLAlchemy database models (the tables stored in PostgreSQL)."""

from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base


class Event(Base):
    """A corporate event such as a workshop, launch or conference."""

    __tablename__ = "events"

    # Unique number given automatically to each event
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    # Short name of the event (required)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    # Longer explanation (optional)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    # When the event happens (indexed so searching by date is fast)
    event_date: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, index=True
    )
    # Where the event takes place
    location: Mapped[str] = mapped_column(String(200), nullable=False)
    # Maximum number of attendees allowed
    max_capacity: Mapped[int] = mapped_column(Integer, nullable=False)

    # All sign-ups for this event. Deleting the event deletes them too.
    registrations: Mapped[list["Registration"]] = relationship(
        back_populates="event", cascade="all, delete-orphan"
    )


class Registration(Base):
    """One employee's sign-up for one event."""

    __tablename__ = "registrations"
    # The database itself refuses the same email twice for the same event
    __table_args__ = (
        UniqueConstraint(
            "event_id", "attendee_email", name="uq_event_attendee_email"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    # Which event this sign-up belongs to
    event_id: Mapped[int] = mapped_column(
        ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True
    )
    attendee_name: Mapped[str] = mapped_column(String(100), nullable=False)
    attendee_email: Mapped[str] = mapped_column(String(255), nullable=False)
    # Filled in automatically by the database when the row is created
    registered_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    event: Mapped["Event"] = relationship(back_populates="registrations")
    

class User(Base):
    """A person who can log in and manage events."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    # unique=True: two accounts cannot share the same email
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    # Only the scrambled (hashed) password is stored, never the real one
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)