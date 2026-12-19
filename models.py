"""SQLAlchemy database models (the tables stored in PostgreSQL)."""

from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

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