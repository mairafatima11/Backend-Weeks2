# Task Management REST API

A production-ready REST API for managing users and tasks using FastAPI, SQLAlchemy ORM, and SQLite.

## Overview

This project demonstrates backend development fundamentals including HTTP methods, REST API design, CRUD operations, ORM relationships, input validation, error handling, linting, and comprehensive testing.

## Tech Stack

- **Framework**: FastAPI 0.109.0
- **ORM**: SQLAlchemy 2.0.25
- **Database**: SQLite
- **Validation**: Pydantic 2.5.3
- **Migrations**: Alembic 1.13.1
- **Testing**: pytest 7.4.3 with pytest-asyncio
- **Linting**: Ruff 0.2.0
- **Web Server**: Uvicorn 0.27.0

## Project Structure

```
backend-rest-api/
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── database.py          # Database configuration and session
│   ├── models.py            # SQLAlchemy ORM models
│   ├── schemas.py           # Pydantic validation schemas
│   ├── crud.py              # Database CRUD operations layer
│   ├── middleware.py        # Request logging and timing middleware
│   ├── __init__.py
│   ├── routes/
│   │   ├── users.py         # User endpoints
│   │   ├── tasks.py         # Task endpoints
│   │   └── __init__.py
│   └── tests/
│       ├── test_users.py    # User endpoint tests
│       ├── test_tasks.py    # Task endpoint tests
│       └── __init__.py
├── alembic/                 # Database migrations
│   ├── env.py               # Alembic environment configuration
│   ├── script.py.mako       # Migration template
│   ├── versions/            # Migration files
│   │   ├── 001_initial_migration.py
│   │   └── __init__.py
│   └── __init__.py
├── alembic.ini              # Alembic configuration
├── requirements.txt         # Project dependencies
├── pyproject.toml           # Ruff linting configuration
├── prompts.md               # Prompt documentation log
├── README.md                # This file
└── .gitignore               # Git ignore rules
```

## Database Models

### User Model
- `id` (Integer, Primary Key)
- `name` (String, Required)
- `email` (String, Unique, Required)
- `created_at` (DateTime)
- **Relationship**: Has many Tasks

### Task Model
- `id` (Integer, Primary Key)
- `title` (String, Required, Min Length: 3)
- `description` (String, Optional)
- `completed` (Boolean, Default: False)
- `user_id` (Integer, Foreign Key)
- `created_at` (DateTime)
- **Relationship**: Belongs to User

## API Endpoints

### Users

| Method | Endpoint | Status | Description |
|--------|----------|--------|-------------|
| POST | `/users` | 201 | Create a new user |
| GET | `/users` | 200 | Get all users |
| GET | `/users/{id}` | 200 | Get a user by ID |
| GET | `/users/{id}/tasks` | 200 | Get all tasks for a user |

### Tasks

| Method | Endpoint | Status | Description |
|--------|----------|--------|-------------|
| POST | `/tasks` | 201 | Create a new task |
| GET | `/tasks` | 200 | Get all tasks |
| GET | `/tasks/{id}` | 200 | Get a task by ID |
| PUT | `/tasks/{id}` | 200 | Update a task |
| DELETE | `/tasks/{id}` | 204 | Delete a task |

### Utility

| Method | Endpoint | Status | Description |
|--------|----------|--------|-------------|
| GET | `/` | 200 | Root endpoint with API info |
| GET | `/health` | 200 | Health check endpoint |
| GET | `/docs` | 200 | Swagger UI documentation |
| GET | `/redoc` | 200 | ReDoc documentation |
| GET | `/openapi.json` | 200 | OpenAPI schema |

## Validation Rules

### User
- `name`: Required, minimum length 1
- `email`: Required, must be valid email, unique across database

### Task
- `title`: Required, minimum length 3
- `description`: Optional string
- `completed`: Optional boolean, defaults to false
- `user_id`: Required, must reference existing user

## HTTP Status Codes

- `200 OK`: Successful GET, PUT request
- `201 Created`: Successful POST request (resource created)
- `204 No Content`: Successful DELETE request
- `400 Bad Request`: Invalid request or duplicate email
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation failure

## Installation

### Prerequisites
- Python 3.9 or higher
- pip package manager

### Step 1: Clone Repository
```bash
cd backend-rest-api
```

### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run Database Migrations
```bash
alembic upgrade head
```

This command creates the `users` and `tasks` tables in the SQLite database.

### Step 5: Run Development Server
```bash
uvicorn app.main:app --reload
```

The server will start at `http://127.0.0.1:8000`

## Usage

### Access API Documentation

**Swagger UI**: http://127.0.0.1:8000/docs
**ReDoc**: http://127.0.0.1:8000/redoc

### Example API Calls

**Create a User:**
```bash
curl -X POST http://127.0.0.1:8000/users \
  -H "Content-Type: application/json" \
  -d '{"name": "John Doe", "email": "john@example.com"}'
```

**Get All Users:**
```bash
curl http://127.0.0.1:8000/users
```

**Create a Task:**
```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Complete Project", "description": "Finish backend API", "user_id": 1}'
```

**Get Task by ID:**
```bash
curl http://127.0.0.1:8000/tasks/1
```

**Update Task:**
```bash
curl -X PUT http://127.0.0.1:8000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'
```

**Delete Task:**
```bash
curl -X DELETE http://127.0.0.1:8000/tasks/1
```

## Testing

The project includes comprehensive pytest tests covering all endpoints, validation rules, and error cases.

### Run All Tests
```bash
pytest
```

### Run Tests with Coverage
```bash
pytest --cov=app
```

### Run Specific Test File
```bash
pytest app/tests/test_users.py
pytest app/tests/test_tasks.py
```

### Run Specific Test
```bash
pytest app/tests/test_users.py::test_create_user_success
```

### Run Tests Verbosely
```bash
pytest -v
```

### Test Coverage

The test suite includes:
- **User Tests** (11 tests):
  - Create user success
  - Create user with duplicate email
  - Create user with invalid email
  - Create user missing required fields
  - Get all users
  - Get user by ID
  - Get user not found
  - Get user's tasks
  - Get tasks for non-existent user

- **Task Tests** (15 tests):
  - Create task success
  - Create task without description
  - Create task with title too short
  - Create task missing required fields
  - Create task with invalid user
  - Get all tasks
  - Get task by ID
  - Get task not found
  - Update task title
  - Update task completion status
  - Update all task fields
  - Update non-existent task
  - Delete task
  - Delete non-existent task

## Linting

This project uses Ruff for Python linting with strict code quality rules.

### Run Linting
```bash
ruff check .
```

### Fix Linting Issues Automatically
```bash
ruff check . --fix
```

### Linting Rules

The project is configured to check for:
- PEP 8 style errors (E/W)
- Logical errors (F)
- Import sorting (I)
- Code complexity (C)
- Common bugs (B)

Configuration is in `pyproject.toml`.

## Database Migrations

This project uses Alembic for database schema management.

### Create New Migration (Auto-detect schema changes)
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply All Pending Migrations
```bash
alembic upgrade head
```

### Rollback One Migration
```bash
alembic downgrade -1
```

### View Migration History
```bash
alembic history
```

### View Current Database Version
```bash
alembic current
```

## Architecture

### Separation of Concerns

- **Models** (`models.py`): SQLAlchemy ORM definitions
- **Schemas** (`schemas.py`): Pydantic validation models for API
- **CRUD Layer** (`crud.py`): Database operations isolated from routes
- **Routes** (`routes/*.py`): HTTP request handling only
- **Middleware** (`middleware.py`): Cross-cutting concerns

### Middleware

The project includes `RequestLoggingMiddleware` that:
- Logs all incoming requests with method and path
- Measures request processing time
- Adds `X-Process-Time` header to responses
- Uses Python's standard logging module

## Error Handling

The API returns meaningful JSON error responses:

### Validation Error (422)
```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "title"],
      "msg": "String should have at least 3 characters",
      "input": "ab"
    }
  ]
}
```

### Not Found Error (404)
```json
{
  "detail": "User not found"
}
```

### Bad Request Error (400)
```json
{
  "detail": "Email already registered"
}
```

## Development Notes

### Adding New Endpoints

1. Create schemas in `schemas.py`
2. Add CRUD operations in `crud.py`
3. Create route handlers in `routes/`
4. Include router in `main.py`

### Adding Database Fields

1. Update model in `models.py`
2. Create migration: `alembic revision --autogenerate -m "Add field"`
3. Apply migration: `alembic upgrade head`
4. Update schemas and CRUD as needed

### Running in Production

For production deployment:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Or use Gunicorn with Uvicorn workers:

```bash
pip install gunicorn
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

## Troubleshooting

### Database Already Locked
If you see "database is locked" error:
- Close any open database connections
- Delete `test.db` if using SQLite for development
- Restart the server

### Migration Conflicts
If migrations have conflicts:
- Check `alembic/versions/` for conflicting migration files
- Delete migrations that haven't been applied
- Create a new migration resolving the schema

### Import Errors
If you see import errors:
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`
- Check PYTHONPATH includes project root

## License

MIT License - Feel free to use this project for learning and development.

## Support

For issues and questions:
1. Check existing documentation
2. Review test files for usage examples
3. Check FastAPI documentation: https://fastapi.tiangolo.com/
4. Check SQLAlchemy documentation: https://docs.sqlalchemy.org/
