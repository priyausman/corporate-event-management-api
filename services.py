"""Business logic and database operations for events."""

from sqlalchemy import select
from sqlalchemy.orm import Session

import models
import schemas


def create_event(db: Session, event_in: schemas.EventCreate) -> models.Event:
    """Create a new event and save it to the database."""
    event = models.Event(**event_in.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)  # reload so we get the generated id
    return event


def get_events(db: Session) -> list[models.Event]:
    """Return all events, ordered by date."""
    query = select(models.Event).order_by(models.Event.event_date)
    return list(db.scalars(query).all())


def get_event(db: Session, event_id: int) -> models.Event | None:
    """Return one event by id, or None if it does not exist."""
    return db.get(models.Event, event_id)


def update_event(
    db: Session, event_id: int, event_in: schemas.EventUpdate
) -> models.Event | None:
    """Replace the details of an existing event.

    Returns the updated event, or None if the event does not exist.
    """
    event = db.get(models.Event, event_id)
    if event is None:
        return None

    # Copy each validated field onto the database object
    for field, value in event_in.model_dump().items():
        setattr(event, field, value)

    db.commit()
    db.refresh(event)
    return event


def delete_event(db: Session, event_id: int) -> bool:
    """Delete an event. Returns False if the event does not exist."""
    event = db.get(models.Event, event_id)
    if event is None:
        return False

    db.delete(event)
    db.commit()
    return True