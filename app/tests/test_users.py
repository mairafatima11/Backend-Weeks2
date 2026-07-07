import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.crud import UserCRUD
from app import schemas

SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"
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


def test_create_user_success():
    """Test creating a user successfully"""
    response = client.post(
        "/users",
        json={"name": "John Doe", "email": "john@example.com"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["email"] == "john@example.com"
    assert "id" in data
    assert "created_at" in data


def test_create_user_duplicate_email():
    """Test that duplicate emails are rejected"""
    client.post(
        "/users",
        json={"name": "John Doe", "email": "john@example.com"},
    )
    response = client.post(
        "/users",
        json={"name": "Jane Doe", "email": "john@example.com"},
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()


def test_create_user_invalid_email():
    """Test that invalid emails are rejected"""
    response = client.post(
        "/users",
        json={"name": "John Doe", "email": "invalid-email"},
    )
    assert response.status_code == 422


def test_create_user_missing_name():
    """Test that missing name is rejected"""
    response = client.post(
        "/users",
        json={"email": "john@example.com"},
    )
    assert response.status_code == 422


def test_create_user_missing_email():
    """Test that missing email is rejected"""
    response = client.post(
        "/users",
        json={"name": "John Doe"},
    )
    assert response.status_code == 422


def test_get_all_users():
    """Test getting all users"""
    client.post(
        "/users",
        json={"name": "John Doe", "email": "john@example.com"},
    )
    client.post(
        "/users",
        json={"name": "Jane Doe", "email": "jane@example.com"},
    )

    response = client.get("/users")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["name"] == "John Doe"
    assert data[1]["name"] == "Jane Doe"


def test_get_user_by_id():
    """Test getting a user by ID"""
    create_response = client.post(
        "/users",
        json={"name": "John Doe", "email": "john@example.com"},
    )
    user_id = create_response.json()["id"]

    response = client.get(f"/users/{user_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == user_id
    assert data["name"] == "John Doe"
    assert data["email"] == "john@example.com"


def test_get_user_not_found():
    """Test that 404 is returned for non-existent user"""
    response = client.get("/users/999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_get_user_tasks():
    """Test getting all tasks for a user"""
    # Create user
    user_response = client.post(
        "/users",
        json={"name": "John Doe", "email": "john@example.com"},
    )
    user_id = user_response.json()["id"]
    client.post(
        "/tasks",
        json={"title": "Task 1", "user_id": user_id},
    )
    client.post(
        "/tasks",
        json={"title": "Task 2", "user_id": user_id},
    )

    response = client.get(f"/users/{user_id}/tasks")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["title"] == "Task 1"
    assert data[1]["title"] == "Task 2"


def test_get_user_tasks_not_found():
    """Test that 404 is returned for non-existent user's tasks"""
    response = client.get("/users/999/tasks")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()
