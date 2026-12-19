"""Application entry point for the Corporate Event Management API."""

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

import models  # noqa: F401  (importing it registers the tables)
from db import Base, engine, get_db

# Create any missing tables in the database when the app starts
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Corporate Event Management API",
    description="Backend API for Acme Corp's internal event system.",
    version="1.0.0",
)


@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    """Check that the API is running and can reach the database."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}