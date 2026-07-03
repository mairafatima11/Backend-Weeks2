import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app import models

from app.main import app
from app.database import Base, get_db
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
    print("\n=== CLEARING DATABASE ===")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    print("Users after reset:", db.query(models.User).count())
    db.close()

    yield


def create_test_user():
    """Helper function to create a test user"""
    response = client.post(
        "/users",
        json={"name": "Test User", "email": "test@example.com"},
    )
    return response.json()["id"]


def test_create_task_success():
    """Test creating a task successfully"""
    user_id = create_test_user()

    response = client.post(
        "/tasks",
        json={
            "title": "Test Task",
            "description": "Test description",
            "user_id": user_id,
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["description"] == "Test description"
    assert data["completed"] is False
    assert data["user_id"] == user_id
    assert "id" in data
    assert "created_at" in data


def test_create_task_without_description():
    """Test creating a task without description"""
    user_id = create_test_user()

    response = client.post(
        "/tasks",
        json={"title": "Test Task", "user_id": user_id},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["description"] is None
    assert data["user_id"] == user_id


def test_create_task_title_too_short():
    """Test that task with title < 3 chars is rejected"""
    user_id = create_test_user()

    response = client.post(
        "/tasks",
        json={"title": "ab", "user_id": user_id},
    )
    assert response.status_code == 422


def test_create_task_missing_title():
    """Test that task without title is rejected"""
    user_id = create_test_user()

    response = client.post(
        "/tasks",
        json={"user_id": user_id},
    )
    assert response.status_code == 422


def test_create_task_invalid_user():
    """Test that task with non-existent user is rejected"""
    response = client.post(
        "/tasks",
        json={"title": "Test Task", "user_id": 999},
    )
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_get_all_tasks():
    """Test getting all tasks"""
    user_id = create_test_user()

    client.post(
        "/tasks",
        json={"title": "Task 1", "user_id": user_id},
    )
    client.post(
        "/tasks",
        json={"title": "Task 2", "user_id": user_id},
    )

    response = client.get("/tasks")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["title"] == "Task 1"
    assert data[1]["title"] == "Task 2"


def test_get_task_by_id():
    """Test getting a task by ID"""
    user_id = create_test_user()

    create_response = client.post(
        "/tasks",
        json={"title": "Test Task", "user_id": user_id},
    )
    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == "Test Task"
    assert data["user_id"] == user_id


def test_get_task_not_found():
    """Test that 404 is returned for non-existent task"""
    response = client.get("/tasks/999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_task_title():
    """Test updating a task title"""
    user_id = create_test_user()

    create_response = client.post(
        "/tasks",
        json={"title": "Old Title", "user_id": user_id},
    )
    task_id = create_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        json={"title": "New Title"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New Title"
    assert data["id"] == task_id


def test_update_task_completed():
    """Test updating task completion status"""
    user_id = create_test_user()

    create_response = client.post(
        "/tasks",
        json={"title": "Test Task", "user_id": user_id},
    )
    task_id = create_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        json={"completed": True},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["completed"] is True


def test_update_task_all_fields():
    """Test updating all task fields"""
    user_id = create_test_user()

    create_response = client.post(
        "/tasks",
        json={"title": "Old Title", "user_id": user_id},
    )
    task_id = create_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "Updated Title",
            "description": "Updated description",
            "completed": True,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["description"] == "Updated description"
    assert data["completed"] is True


def test_update_task_not_found():
    """Test that 404 is returned when updating non-existent task"""
    response = client.put(
        "/tasks/999",
        json={"title": "New Title"},
    )
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_delete_task():
    """Test deleting a task"""
    user_id = create_test_user()

    create_response = client.post(
        "/tasks",
        json={"title": "Test Task", "user_id": user_id},
    )
    task_id = create_response.json()["id"]

    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204

    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 404


def test_delete_task_not_found():
    """Test that 404 is returned when deleting non-existent task"""
    response = client.delete("/tasks/999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()
