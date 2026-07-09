# Prompts Log

## Week 2 — Backend REST API

---

## Project Setup

**Prompt**

"How should I structure a FastAPI project with routes, models, schemas, and CRUD files?"

**Used output to create**

- app/models.py
- app/schemas.py
- app/crud.py
- app/routes/

---

## Database Models

**Prompt**

"Create SQLAlchemy models for User and Task with a one-to-many relationship."

**Used as reference while implementing**

- User model
- Task model
- One-to-many relationship between users and tasks

---

## CRUD Functions

**Prompt**

"Show an example of CRUD operations for a FastAPI application using SQLAlchemy."

**Used for**

- create_user()
- get_user()
- create_task()
- update_task()

Modified the implementation to fit the project requirements.

---

## Validation

**Prompt**

"How can I validate emails and minimum title length with Pydantic?"

**Applied**

- EmailStr validation
- Minimum task title length
- Request body validation

---

## Testing

**Prompt**

"How do I test FastAPI endpoints using pytest and TestClient?"

**Used to create**

- User endpoint tests
- Task endpoint tests

Modified assertions and fixtures to match the project.

---

## Alembic

**Prompt**

"How do I configure Alembic with SQLAlchemy and SQLite?"

**Used for**

- alembic.ini
- env.py
- Initial migration

---

## README

**Prompt**

"Generate a README template for a FastAPI CRUD API project."

**Outcome**

Edited and expanded before final submission.

---

# Week 3 — Authentication, Authorization & Frontend Integration

---

## JWT Authentication

**Prompt**

"How do I implement JWT authentication in FastAPI using OAuth2PasswordBearer, python-jose and Passlib?"

**Used for**

- JWT token generation
- Access token validation
- Login endpoint
- Authentication utilities in `auth.py`

---

## Password Hashing

**Prompt**

"How do I securely hash and verify passwords in FastAPI?"

**Applied**

- Password hashing using bcrypt
- Password verification during login
- Secure password storage

---

## Authentication Routes

**Prompt**

"Create authentication endpoints for registration, login and current user."

**Created**

- POST /auth/register
- POST /auth/login
- GET /auth/me
- POST /auth/refresh

---

## Authorization

**Prompt**

"How can I implement role-based authorization in FastAPI?"

**Applied**

- User/Admin roles
- Permission checks
- Protected endpoints
- Authorization dependencies

---

## Dependencies

**Prompt**

"How can reusable authentication dependencies be implemented in FastAPI?"

**Created**

- dependencies.py
- Current authenticated user dependency
- Role verification dependency

---

## Updating Existing CRUD Routes

**Prompt**

"Protect existing CRUD endpoints using JWT authentication."

**Updated**

- Users routes
- Tasks routes
- Authentication required for protected resources
- Ownership checks
- Permission validation

---

## CORS Configuration

**Prompt**

"How do I configure CORS in FastAPI so that a React frontend can access the backend?"

**Applied**

- Added CORSMiddleware
- Configured allowed origins
- Enabled credentials
- Allowed required HTTP methods and headers

---

## Frontend Authentication

**Prompt**

"How do I connect a React frontend with a FastAPI backend using JWT authentication?"

**Created**

- AuthContext
- Login page
- Register page
- Dashboard
- ProtectedRoute component
- API client with Authorization header

---

## React Authentication State

**Prompt**

"How can authentication state be managed using React Context?"

**Applied**

- Context API
- Login state
- Logout functionality
- Token persistence
- Protected navigation

---

## API Client

**Prompt**

"Create a reusable API client for authenticated requests."

**Created**

- apiClient.js
- Automatic Authorization header
- Error handling
- Token management

---

## Frontend Validation

**Prompt**

"How can login and registration forms be validated?"

**Applied**

- Email validation
- Password validation
- Required fields
- User-friendly validation messages

---

## API Testing

**Prompt**

"Write pytest tests for authentication, authorization and protected CRUD endpoints."

**Created**

- Authentication tests
- Login tests
- Registration tests
- Authorization tests
- CRUD permission tests
- Invalid credential tests
- Unauthorized access tests

---

## Integration Testing

**Prompt**

"How can an end-to-end authentication workflow be tested?"

**Created**

Integration tests covering:

- User registration
- Login
- JWT generation
- Authenticated CRUD operations
- Authorization
- Complete application workflow

---

## Error Handling

**Prompt**

"How should authentication and authorization errors be handled?"

**Applied**

- 400 Bad Request
- 401 Unauthorized
- 403 Forbidden
- 404 Not Found
- Consistent API responses

---

## Refactoring

**Prompt**

"Review the authentication implementation and suggest improvements."

**Applied**

- Improved project structure
- Reduced duplicated code
- Simplified authentication logic
- Improved readability

---

## Documentation

**Prompt**

"Update the documentation after implementing authentication and frontend integration."

**Updated**

- README
- prompts.md
- API documentation
- Authentication workflow documentation

---

## Outcome

Week 3 implementation included:

### Backend

- JWT authentication
- Password hashing
- Role-based authorization
- Protected CRUD endpoints
- CORS configuration
- Authentication middleware
- API tests
- Integration tests

### Frontend

- Login page
- Registration page
- Dashboard
- Protected routes
- Authentication context
- API client
- Frontend/backend integration
- Authentication-aware navigation

### Testing

- Authentication tests
- Authorization tests
- CRUD tests
- Integration tests
- Error-path testing

### Assignment Requirements Completed

- JWT authentication added
- Role-based authorization implemented
- Frontend connected with backend
- API tests covering authentication and CRUD
- End-to-end integration test implemented
- prompts.md updated