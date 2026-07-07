# Prompts Log

## Project Setup

Prompt:
"How should I structure a FastAPI project with routes, models, schemas, and CRUD files?"

Used output to create:
- app/models.py
- app/schemas.py
- app/crud.py
- app/routes/

---

## Database Models

Prompt:
"Create SQLAlchemy models for User and Task with a one-to-many relationship."

Used as reference while implementing:
- User model
- Task model
- Relationship between users and tasks

---

## CRUD Functions

Prompt:
"Show an example of CRUD operations for a FastAPI app using SQLAlchemy."

Used for:
- create_user()
- get_user()
- create_task()
- update_task()

Modified code to match project requirements.

---

## Validation

Prompt:
"How can I validate emails and minimum title length with Pydantic?"

Applied:
- EmailStr validation
- Task title minimum length

---

## Testing

Prompt:
"How do I test FastAPI endpoints using pytest and TestClient?"

Used to create:
- User endpoint tests
- Task endpoint tests

Adjusted assertions and fixtures to fit project structure.

---

## Alembic

Prompt:
"How do I configure Alembic with SQLAlchemy and SQLite?"

Used for:
- alembic.ini
- env.py
- initial migration

---

## README

Prompt:
"Generate a README template for a FastAPI CRUD API project."

Edited and expanded before final submission.