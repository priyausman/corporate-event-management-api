"""Application entry point for the Corporate Event Management API."""

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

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


@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    """Check that the API is running and can reach the database."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@app.post(
    "/events",
    response_model=schemas.EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Events"],
    summary="Create a new event",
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
def list_events(db: Session = Depends(get_db)):
    """Return every event, ordered by date."""
    return services.get_events(db)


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
    responses={404: {"description": EVENT_NOT_FOUND}},
    tags=["Events"],
    summary="Update an existing event",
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
    responses={404: {"description": EVENT_NOT_FOUND}},
    tags=["Events"],
    summary="Delete an event",
)
def delete_event(event_id: int, db: Session = Depends(get_db)):
    """Delete an event by its id."""
    if not services.delete_event(db, event_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=EVENT_NOT_FOUND)