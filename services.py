"""Business logic and database operations for events and registrations."""
from datetime import date, datetime, time, timedelta
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import auth
import models
import schemas


# ---------------------------------------------------------------------------
# Custom errors. main.py converts these into HTTP status codes.
# ---------------------------------------------------------------------------
class EventNotFoundError(Exception):
    """Raised when an event id does not exist."""


class RegistrationNotFoundError(Exception):
    """Raised when a registration id does not exist."""


class DuplicateRegistrationError(Exception):
    """Raised when an attendee is already registered for the event."""


class EventFullError(Exception):
    """Raised when an event has reached its maximum capacity."""


class DuplicateEmailError(Exception):
    """Raised when an account with this email already exists."""


# ---------------------------------------------------------------------------
# Event operations
# ---------------------------------------------------------------------------
def create_event(db: Session, event_in: schemas.EventCreate) -> models.Event:
    """Create a new event and save it to the database."""
    event = models.Event(**event_in.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)  # reload so we get the generated id
    return event


def get_events(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    title: str | None = None,
    event_date: date | None = None,
) -> list[models.Event]:
    """Return events ordered by date, with optional filters and paging.

    Args:
        skip: how many events to skip from the start (for paging).
        limit: the maximum number of events to return.
        title: only events whose title contains this text (any case).
        event_date: only events happening on this calendar day.
    """
    query = select(models.Event)

    if title:
        # autoescape makes characters like % behave as plain text
        query = query.where(
            models.Event.title.icontains(title, autoescape=True)
        )

    if event_date:
        # Events store date AND time, so match anything within that day
        day_start = datetime.combine(event_date, time.min)
        day_end = day_start + timedelta(days=1)
        query = query.where(
            models.Event.event_date >= day_start,
            models.Event.event_date < day_end,
        )

    query = (
        query.order_by(models.Event.event_date).offset(skip).limit(limit)
    )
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


# ---------------------------------------------------------------------------
# Registration operations
# ---------------------------------------------------------------------------
def register_for_event(
    db: Session, event_id: int, reg_in: schemas.RegistrationCreate
) -> models.Registration:
    """Register an attendee for an event, enforcing the business rules.

    Raises:
        EventNotFoundError: the event does not exist.
        DuplicateRegistrationError: this email is already registered.
        EventFullError: the event has no seats left.
    """
    # Rule 3: the event must exist. with_for_update locks the event row so
    # two people cannot grab the last seat at the same moment.
    event = db.get(models.Event, event_id, with_for_update=True)
    if event is None:
        raise EventNotFoundError(f"Event {event_id} not found")

    # Rule 1: the same email cannot register for the same event twice
    existing = db.scalar(
        select(models.Registration.id).where(
            models.Registration.event_id == event_id,
            models.Registration.attendee_email == reg_in.attendee_email,
        )
    )
    if existing is not None:
        raise DuplicateRegistrationError("Already registered for this event")

    # Rule 2: the event cannot take more people than its capacity
    registered_count = db.scalar(
        select(func.count())
        .select_from(models.Registration)
        .where(models.Registration.event_id == event_id)
    )
    if registered_count >= event.max_capacity:
        raise EventFullError("Event has reached its maximum capacity")

    registration = models.Registration(
        event_id=event_id, **reg_in.model_dump()
    )
    db.add(registration)
    try:
        db.commit()
    except IntegrityError:
        # The database's unique constraint caught a duplicate we missed
        db.rollback()
        raise DuplicateRegistrationError("Already registered for this event")
    db.refresh(registration)
    return registration


def get_event_registrations(
    db: Session, event_id: int
) -> list[models.Registration]:
    """Return all registrations for an event, oldest first.

    Raises:
        EventNotFoundError: the event does not exist.
    """
    if db.get(models.Event, event_id) is None:
        raise EventNotFoundError(f"Event {event_id} not found")

    query = (
        select(models.Registration)
        .where(models.Registration.event_id == event_id)
        .order_by(models.Registration.registered_at)
    )
    return list(db.scalars(query).all())


def cancel_registration(db: Session, registration_id: int) -> None:
    """Cancel (delete) a registration.

    Raises:
        RegistrationNotFoundError: the registration does not exist.
    """
    registration = db.get(models.Registration, registration_id)
    if registration is None:
        raise RegistrationNotFoundError(
            f"Registration {registration_id} not found"
        )

    db.delete(registration)
    db.commit()


# ---------------------------------------------------------------------------
# User operations
# ---------------------------------------------------------------------------
def create_user(db: Session, user_in: schemas.UserCreate) -> models.User:
    """Create a new user account with a hashed password.

    Raises:
        DuplicateEmailError: an account with this email already exists.
    """
    existing = db.scalar(
        select(models.User).where(models.User.email == user_in.email)
    )
    if existing is not None:
        raise DuplicateEmailError("An account with this email already exists")

    user = models.User(
        email=user_in.email,
        hashed_password=auth.hash_password(user_in.password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        # The unique constraint caught a duplicate we missed
        db.rollback()
        raise DuplicateEmailError("An account with this email already exists")
    db.refresh(user)
    return user


def authenticate_user(
    db: Session, email: str, password: str
) -> models.User | None:
    """Return the user if the email and password are correct, else None."""
    user = db.scalar(
        select(models.User).where(models.User.email == email.lower())
    )
    if user is None or not auth.verify_password(password, user.hashed_password):
        return None
    return user