import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.crud import UserCRUD
from app import schemas

SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test_auth.db"
engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_database():
    """Clear database before each test"""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def test_register_user_success():
    """Test user registration with valid credentials"""
    response = client.post(
        "/auth/register",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["email"] == "john@example.com"
    assert data["role"] == "user"
    assert "id" in data
    assert "created_at" in data
    assert "password_hash" not in data


def test_register_user_duplicate_email():
    """Test that duplicate emails are rejected during registration"""
    client.post(
        "/auth/register",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    response = client.post(
        "/auth/register",
        json={
            "name": "Jane Doe",
            "email": "john@example.com",
            "password": "secure_password_456"
        },
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()


def test_register_user_password_too_short():
    """Test that passwords shorter than 8 characters are rejected"""
    response = client.post(
        "/auth/register",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "password": "short"
        },
    )
    assert response.status_code == 422


def test_register_user_invalid_email():
    """Test that invalid emails are rejected"""
    response = client.post(
        "/auth/register",
        json={
            "name": "John Doe",
            "email": "invalid-email",
            "password": "secure_password_123"
        },
    )
    assert response.status_code == 422


def test_login_success():
    """Test successful login"""
    # Register first
    client.post(
        "/auth/register",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    
    # Login
    response = client.post(
        "/auth/login",
        json={
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "john@example.com"
    assert data["user"]["role"] == "user"


def test_login_invalid_email():
    """Test login with non-existent email"""
    response = client.post(
        "/auth/login",
        json={
            "email": "nonexistent@example.com",
            "password": "any_password"
        },
    )
    assert response.status_code == 401
    assert "invalid" in response.json()["detail"].lower()


def test_login_wrong_password():
    """Test login with wrong password"""
    # Register first
    client.post(
        "/auth/register",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    
    # Try to login with wrong password
    response = client.post(
        "/auth/login",
        json={
            "email": "john@example.com",
            "password": "wrong_password"
        },
    )
    assert response.status_code == 401
    assert "invalid" in response.json()["detail"].lower()

def test_get_current_user_with_valid_token():
    """Test getting current user info with valid token"""
    # Register and login
    client.post(
        "/auth/register",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    
    login_response = client.post(
        "/auth/login",
        json={
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    token = login_response.json()["access_token"]
    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "john@example.com"
    assert data["name"] == "John Doe"


def test_get_current_user_without_token():
    """Test that endpoints requiring auth fail without token"""
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_get_current_user_with_invalid_token():
    """Test that invalid token is rejected"""
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid_token_123"}
    )
    assert response.status_code == 401

def test_refresh_token():
    """Test token refresh endpoint"""
    # Register and login
    client.post(
        "/auth/register",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    
    login_response = client.post(
        "/auth/login",
        json={
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    token = login_response.json()["access_token"]
    
    # Refresh token
    response = client.post(
        "/auth/refresh",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    # New token should be different from old one
    assert data["access_token"] != token


def test_create_task_requires_auth():
    """Test that creating a task requires authentication"""
    client.post(
        "/auth/register",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    response = client.post(
        "/tasks",
        json={
            "title": "My Task",
            "user_id": 1,
        }
    )
    assert response.status_code == 401


def test_create_task_with_valid_auth():
    """Test creating a task with valid authentication"""
    # Register and login
    client.post(
        "/auth/register",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    
    login_response = client.post(
        "/auth/login",
        json={
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    token = login_response.json()["access_token"]
    user_id = login_response.json()["user"]["id"]

    response = client.post(
        "/tasks",
        json={
            "title": "My Task",
            "user_id": user_id,
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "My Task"
    assert data["user_id"] == user_id


def test_user_cannot_create_task_for_another_user():
    """Test that users can't create tasks for other users"""
    user1 = client.post(
        "/auth/register",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    ).json()
    
    client.post(
        "/auth/register",
        json={
            "name": "Jane Doe",
            "email": "jane@example.com",
            "password": "secure_password_456"
        },
    )
    
    login_response = client.post(
        "/auth/login",
        json={
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    token = login_response.json()["access_token"]
    
    response = client.post(
        "/tasks",
        json={
            "title": "Jane's Task",
            "user_id": 2,  # Jane's ID
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 403
    assert "own tasks" in response.json()["detail"].lower()