"""Database connection and configuration.

Reads the DATABASE_URL from the .env file, creates the SQLAlchemy engine,
and provides a session dependency that FastAPI endpoints can use.
"""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Load variables from the .env file into the environment
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set. Add it to your .env file.")

# The engine is the connection to PostgreSQL.
# pool_pre_ping checks a connection is alive before using it.
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# Each request gets its own session (a short conversation with the database).
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Parent class that all database models will inherit from."""


def get_db():
    """Give an endpoint a database session, then close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()