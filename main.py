"""Application entry point for the Corporate Event Management API."""

from datetime import date

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import text
from sqlalchemy.orm import Session

import auth
import models  # noqa: F401  (importing it registers the tables)
import schemas
import services
from db import Base, engine, get_db

# Create any missing tables in the database when the app starts
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Corporate Event Management API",
    description="Backend API for Acme Corp's internal event system.",
    version="1.0.0",
)

EVENT_NOT_FOUND = "Event not found"
REGISTRATION_NOT_FOUND = "Registration not found"
NOT_AUTHENTICATED = "Missing or invalid access token"


@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    """Check that the API is running and can reach the database."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


# ---------------------------------------------------------------------------
# Authentication endpoints
# ---------------------------------------------------------------------------
@app.post(
    "/auth/register",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "An account with this email exists"}},
    tags=["Authentication"],
    summary="Create a user account",
)
def register_user(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    """Create a new user account. The password is stored hashed."""
    try:
        return services.create_user(db, user_in)
    except services.DuplicateEmailError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(error))


@app.post(
    "/auth/login",
    response_model=schemas.Token,
    responses={401: {"description": "Incorrect email or password"}},
    tags=["Authentication"],
    summary="Log in and receive an access token",
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """Log in with email and password to receive an access token.

    The login form calls the email field "username", so type your email there.
    """
    user = services.authenticate_user(db, form_data.username, form_data.password)
    if user is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return schemas.Token(access_token=auth.create_access_token(user.email))


# ---------------------------------------------------------------------------
# Event endpoints (create, update and delete require login)
# ---------------------------------------------------------------------------
@app.post(
    "/events",
    response_model=schemas.EventResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(auth.get_current_user)],
    responses={401: {"description": NOT_AUTHENTICATED}},
    tags=["Events"],
    summary="Create a new event (login required)",
)
def create_event(event_in: schemas.EventCreate, db: Session = Depends(get_db)):
    """Create a new event. Invalid data is rejected with a 422 error."""
    return services.create_event(db, event_in)


@app.get(
    "/events",
    response_model=list[schemas.EventResponse],
    tags=["Events"],
    summary="Retrieve all events",
)
def list_events(
    skip: int = Query(0, ge=0, description="Number of events to skip"),
    limit: int = Query(
        10, ge=1, le=100, description="Maximum number of events to return"
    ),
    title: str | None = Query(
        None, description="Only events whose title contains this text"
    ),
    event_date: date | None = Query(
        None, alias="date", description="Only events on this date (YYYY-MM-DD)"
    ),
    db: Session = Depends(get_db),
):
    """Return events ordered by date, with optional paging and filters."""
    return services.get_events(
        db, skip=skip, limit=limit, title=title, event_date=event_date
    )


@app.get(
    "/events/{event_id}",
    response_model=schemas.EventResponse,
    responses={404: {"description": EVENT_NOT_FOUND}},
    tags=["Events"],
    summary="Retrieve a specific event",
)
def get_event(event_id: int, db: Session = Depends(get_db)):
    """Return one event by its id."""
    event = services.get_event(db, event_id)
    if event is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=EVENT_NOT_FOUND)
    return event


@app.put(
    "/events/{event_id}",
    response_model=schemas.EventResponse,
    dependencies=[Depends(auth.get_current_user)],
    responses={
        401: {"description": NOT_AUTHENTICATED},
        404: {"description": EVENT_NOT_FOUND},
    },
    tags=["Events"],
    summary="Update an existing event (login required)",
)
def update_event(
    event_id: int, event_in: schemas.EventUpdate, db: Session = Depends(get_db)
):
    """Replace the details of an existing event."""
    event = services.update_event(db, event_id, event_in)
    if event is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=EVENT_NOT_FOUND)
    return event


@app.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(auth.get_current_user)],
    responses={
        401: {"description": NOT_AUTHENTICATED},
        404: {"description": EVENT_NOT_FOUND},
    },
    tags=["Events"],
    summary="Delete an event (login required)",
)
def delete_event(event_id: int, db: Session = Depends(get_db)):
    """Delete an event by its id."""
    if not services.delete_event(db, event_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=EVENT_NOT_FOUND)


# ---------------------------------------------------------------------------
# Registration endpoints
# ---------------------------------------------------------------------------
@app.post(
    "/events/{event_id}/registrations",
    response_model=schemas.RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        404: {"description": EVENT_NOT_FOUND},
        409: {"description": "Duplicate registration or event is full"},
    },
    tags=["Registrations"],
    summary="Register for an event",
)
def register_for_event(
    event_id: int,
    reg_in: schemas.RegistrationCreate,
    db: Session = Depends(get_db),
):
    """Register an attendee for an event.

    Fails with 404 if the event does not exist, or 409 if the attendee is
    already registered or the event has reached its capacity.
    """
    try:
        return services.register_for_event(db, event_id, reg_in)
    except services.EventNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=EVENT_NOT_FOUND)
    except (
        services.DuplicateRegistrationError,
        services.EventFullError,
    ) as error:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(error))


@app.get(
    "/events/{event_id}/registrations",
    response_model=list[schemas.RegistrationResponse],
    responses={404: {"description": EVENT_NOT_FOUND}},
    tags=["Registrations"],
    summary="View all registrations for an event",
)
def list_event_registrations(event_id: int, db: Session = Depends(get_db)):
    """Return everyone registered for the given event."""
    try:
        return services.get_event_registrations(db, event_id)
    except services.EventNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=EVENT_NOT_FOUND)


@app.delete(
    "/registrations/{registration_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"description": REGISTRATION_NOT_FOUND}},
    tags=["Registrations"],
    summary="Cancel a registration",
)
def cancel_registration(registration_id: int, db: Session = Depends(get_db)):
    """Cancel a registration by its id."""
    try:
        services.cancel_registration(db, registration_id)
    except services.RegistrationNotFoundError:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, detail=REGISTRATION_NOT_FOUND
        )