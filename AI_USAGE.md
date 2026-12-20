# AI Usage Documentation

**Assignment:** Corporate Event Management API (FastAPI + PostgreSQL)
**Student:** Pirya Usman
**Instructor:** Osama Izhar

## 1. Statement

I used an AI assistant throughout this project as a step-by-step guide.
The assistant explained concepts, proposed the code for each file, and helped
me debug errors. I created the repository and branches, typed or pasted the
code into my files, ran the server, tested every endpoint in Swagger,
committed my work, and merged the pull requests myself.

## 2. Tools and models

| Tool | Model | Used for |
|---|---|---|
| Claude (claude.ai web and mobile app) | Claude Sonnet 5.5 (selected in the model menu) | Explaining the assignment, guiding the Git workflow, writing and explaining the code, debugging, drafting the README |

## 3. Configuration and settings

- Claude free plan; default settings, no custom system prompt or extensions.
- Chat run in the Claude app with web search available.
- The assistant was asked to guide me one small step at a time, in plain
  language, with real-world analogies.

## 4. How AI was used, feature by feature

| Branch | What AI helped with | What I did myself |
|---|---|---|
| `feature/project-setup` | Explained the project structure; wrote `db.py` and a health-check endpoint | Created the repo, venv, Neon database and `.env`; ran and tested it |
| `feature/event-crud` | Wrote `models.py`, `schemas.py`, `services.py` and the five event endpoints | Pasted the code, tested all endpoints in Swagger, committed and merged |
| `feature/registrations` | Designed the registrations table and wrote the business rules (duplicate, capacity, missing event) | Tested every rule and status code, fixed a missing schema |
| `feature/pagination-search` | Wrote the paging and filtering query | Edited `services.py` and `main.py`, tested each filter |
| `feature/jwt-auth` | Explained JWT and password hashing; wrote `auth.py` and the register/login endpoints | Generated my own secret key, tested login, 401 and protected routes |
| `docs/readme`, `docs/screenshots`, `docs/ai-usage` | Drafted the README and this document | Took all Swagger screenshots myself |

## 5. Prompts used

My prompts are in the full chat history (section 6), where they appear
word for word. In summary, my prompts covered these stages:

1. Asking the assistant to explain the assignment and its PDF in detail.
2. Asking what events, endpoints and the five files mean.
3. Creating the GitHub repository, branches and the Git workflow, step by step.
4. Setting up Python, the virtual environment, libraries and the Neon database.
5. Asking for help with errors, for example the database driver error.
6. Building each feature and asking why each file and function exists.
7. Choosing the bonus features (pagination, search and JWT) and asking what they involve.
8. Reading the grading rubric, then the README and screenshots.

## 6. Complete chat history

The complete chat history is included in this repository:

- Shared link: *(https://claude.ai/share/df97933f-044a-48f6-8ec5-075050609fcd)*
The conversation was too long to export as a PDF without losing parts of it,
so a shared link is provided instead.

## 7. Problems I found and fixed

- The newest SQLAlchemy looked for a different PostgreSQL driver than the one
  I installed; I fixed it by using `postgresql+psycopg2://` in my `.env`.
- `requirements.txt` ended up empty at first; I rebuilt it from `pip freeze`.
- The AI's instructions once left out a commit of `main.py`; I noticed the Git
  error, committed the missing file and merged it.
- A schema I pasted had not been saved; the startup error told me, and I added it.

## 8. Understanding my code

I can explain every file:

- `db.py` connects to PostgreSQL and gives each request a database session.
- `models.py` defines the events, registrations and users tables.
- `schemas.py` validates incoming data with Pydantic and shapes responses.
- `services.py` holds the business rules, separate from the web routes.
- `auth.py` hashes passwords and creates and checks JWT tokens.
- `main.py` defines the endpoints and turns service errors into HTTP codes.