# Corporate Event Management API

A REST API for Acme Corp's internal event system, built with **FastAPI**,
**PostgreSQL** and **SQLAlchemy 2.0**. Employees can create and manage
events (product launches, workshops, team-building activities, conferences),
register for them, and cancel registrations.

## Features

- Full CRUD for events
- Event registrations with business rules:
  - the same email cannot register for the same event twice (409)
  - an event cannot go over its maximum capacity (409)
  - registering for a non-existent event is rejected (404)
- Pydantic validation (empty title, invalid date, capacity must be above 0, ...)
- Correct HTTP status codes and readable error messages
- Interactive Swagger documentation at `/docs`
- **Bonus:** pagination (`skip`, `limit`)
- **Bonus:** search and filtering by title and date
- **Bonus:** JWT authentication (register, login, protected routes)

## Tech stack

FastAPI, PostgreSQL (hosted on Neon), SQLAlchemy 2.0, Pydantic v2,
PyJWT, pwdlib (Argon2 password hashing).

## Project structure

| File | Purpose |
|---|---|
| `db.py` | Database connection and configuration |
| `models.py` | SQLAlchemy database models (events, registrations, users) |
| `schemas.py` | Pydantic schemas for request validation and responses |
| `services.py` | Business logic and database operations |
| `auth.py` | Password hashing, JWT creation and the current-user check |
| `main.py` | API endpoints and application entry point |

A request flows like this: `main.py` receives it, `schemas.py` validates
the data, `services.py` applies the business rules and talks to the
database through `models.py` and `db.py`, then `main.py` returns the response.

## Installation

1. Clone the repository:

   ```
   git clone https://github.com/priyausman/corporate-event-management-api.git
   cd corporate-event-management-api
   ```

2. Create and activate a virtual environment:

   ```
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   ```

3. Install the dependencies:

   ```
   pip install -r requirements.txt
   ```

## Database configuration

The project uses PostgreSQL. Any PostgreSQL database works; this project
was built with a free database from [Neon](https://neon.tech).

1. Create a PostgreSQL database and copy its connection string.
2. Copy `.env.example` to a new file named `.env`.
3. Fill in the values:

   | Variable | Description |
   |---|---|
   | `DATABASE_URL` | Connection string. It must start with `postgresql+psycopg2://` (if your provider gives `postgresql://`, add `+psycopg2` after `postgresql`). |
   | `SECRET_KEY` | Long random string used to sign tokens. Generate one with `python -c "import secrets; print(secrets.token_hex(32))"` |
   | `ACCESS_TOKEN_EXPIRE_MINUTES` | How long a login token stays valid (default 30) |

The tables are created automatically when the application starts.
Never commit your `.env` file; it is listed in `.gitignore`.

## Running the application

```
uvicorn main:app --reload
```

Open the interactive documentation at http://127.0.0.1:8000/docs

## Endpoints

| Method | Endpoint | Description | Login required |
|---|---|---|---|
| POST | `/auth/register` | Create a user account | No |
| POST | `/auth/login` | Log in and receive an access token | No |
| POST | `/events` | Create an event | **Yes** |
| GET | `/events` | List events (supports paging and filters) | No |
| GET | `/events/{id}` | Get one event | No |
| PUT | `/events/{id}` | Update an event | **Yes** |
| DELETE | `/events/{id}` | Delete an event | **Yes** |
| POST | `/events/{id}/registrations` | Register for an event | No |
| GET | `/events/{id}/registrations` | List registrations for an event | No |
| DELETE | `/registrations/{id}` | Cancel a registration | No |

### Pagination and search

```
GET /events?skip=0&limit=10
GET /events?title=Python
GET /events?date=2026-11-20
GET /events?title=Python&date=2026-11-20&skip=0&limit=5
```

### Using authentication in Swagger

1. Call `POST /auth/register` to create an account.
2. Click the **Authorize** button at the top of `/docs`.
3. Enter your email as the username, and your password, then click Authorize.
4. Protected endpoints (create, update and delete events) now work.

Without a valid token, protected endpoints return `401 Unauthorized`.

## Status codes

| Code | Meaning |
|---|---|
| 200 | Successful retrieval or update |
| 201 | Resource created |
| 204 | Successful deletion |
| 401 | Missing or invalid token |
| 404 | Event or registration not found |
| 409 | Duplicate registration, or event is full |
| 422 | Invalid request data |

## Tests

Automated tests are not included in this version.

## Screenshots

Swagger UI screenshots are in the `screenshots/` folder.