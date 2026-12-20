"""Security helpers: password hashing, JWT tokens and the current-user check."""

import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
from db import get_db

# Load variables from the .env file
load_dotenv()

# The secret key signs every token. It must never be written in the code.
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is not set. Add it to your .env file.")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

# Scrambles passwords with a modern, safe method (Argon2)
password_hasher = PasswordHash.recommended()

# Tells FastAPI to read the token from the "Authorization" header, and tells
# Swagger which URL to use for logging in (this creates the Authorize button)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def hash_password(password: str) -> str:
    """Return a scrambled version of the password that is safe to store."""
    return password_hasher.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check a typed password against the stored scrambled version."""
    return password_hasher.verify(plain_password, hashed_password)


def create_access_token(subject: str) -> str:
    """Create a signed token that identifies a user and expires soon.

    Args:
        subject: the value that identifies the user (their email).
    """
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {"sub": subject, "exp": expires_at}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> models.User:
    """Return the logged-in user, or raise 401 if the token is bad.

    Add this as a dependency to any endpoint that requires login.
    """
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        raise credentials_error

    email = payload.get("sub")
    if email is None:
        raise credentials_error

    user = db.scalar(select(models.User).where(models.User.email == email))
    if user is None:
        raise credentials_error
    return user