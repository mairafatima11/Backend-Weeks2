"""
tests the complete workflow:
User registration
User login
Task creation
Task retrieval
Task update
Task completion
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db

SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test_integration.db"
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


@pytest.fixture
def registered_user():
    """Fixture for a registered user"""
    response = client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "testuser@example.com",
            "password": "secure_password_123"
        },
    )
    return response.json()


@pytest.fixture
def authenticated_token(registered_user):
    """Fixture for an authenticated token"""
    response = client.post(
        "/auth/login",
        json={
            "email": "testuser@example.com",
            "password": "secure_password_123"
        },
    )
    return response.json()["access_token"]

def test_happy_path_user_registration():
    """Test the happy path for user registration"""
    response = client.post(
        "/auth/register",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "password": "secure_password_123"
        },
    )
    
    assert response.status_code == 201
    user = response.json()
    assert user["email"] == "john@example.com"
    assert user["name"] == "John Doe"
    assert user["role"] == "user"
    assert user["id"] is not None

def test_happy_path_user_login(registered_user):
    """Test the happy path for user login"""
    response = client.post(
        "/auth/login",
        json={
            "email": registered_user["email"],
            "password": "secure_password_123"
        },
    )
    
    assert response.status_code == 200
    token_data = response.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"
    assert token_data["user"]["email"] == registered_user["email"]

def test_happy_path_full_crud_workflow(registered_user, authenticated_token):
    """
    Test the complete happy path:
    1. User creates a task
    2. User retrieves the task
    3. User updates the task
    4. User completes the task
    5. User views all their tasks
    """
    user_id = registered_user["id"]
    headers = {"Authorization": f"Bearer {authenticated_token}"}
    create_response = client.post(
        "/tasks",
        json={
            "title": "Complete Project",
            "description": "Finish the internship project",
            "user_id": user_id,
        },
        headers=headers
    )
    assert create_response.status_code == 201
    task = create_response.json()
    task_id = task["id"]
    assert task["title"] == "Complete Project"
    assert task["description"] == "Finish the internship project"
    assert task["completed"] is False
    get_response = client.get(
        f"/tasks/{task_id}",
        headers=headers
    )
    assert get_response.status_code == 200
    retrieved_task = get_response.json()
    assert retrieved_task["id"] == task_id
    assert retrieved_task["title"] == "Complete Project"
    update_response = client.put(
        f"/tasks/{task_id}",
        json={
            "description": "Finish the internship project by Friday",
        },
        headers=headers
    )
    assert update_response.status_code == 200
    updated_task = update_response.json()
    assert updated_task["description"] == "Finish the internship project by Friday"
    assert updated_task["title"] == "Complete Project"  
    complete_response = client.put(
        f"/tasks/{task_id}",
        json={"completed": True},
        headers=headers
    )
    assert complete_response.status_code == 200
    completed_task = complete_response.json()
    assert completed_task["completed"] is True
    client.post(
        "/tasks",
        json={
            "title": "Review Code",
            "user_id": user_id,
        },
        headers=headers
    )
    
    list_response = client.get(
        "/tasks",
        headers=headers
    )
    assert list_response.status_code == 200
    tasks = list_response.json()
    assert len(tasks) == 2
    task_titles = [t["title"] for t in tasks]
    assert "Complete Project" in task_titles
    assert "Review Code" in task_titles

def test_happy_path_user_task_retrieval(registered_user, authenticated_token):
    """Test user can retrieve their tasks through the user endpoint"""
    user_id = registered_user["id"]
    headers = {"Authorization": f"Bearer {authenticated_token}"}
    
    # Create tasks
    client.post(
        "/tasks",
        json={"title": "Task 1", "user_id": user_id},
        headers=headers
    )
    client.post(
        "/tasks",
        json={"title": "Task 2", "user_id": user_id},
        headers=headers
    )
    response = client.get(
        f"/users/{user_id}/tasks",
        headers=headers
    )
    
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 2
    assert all(t["user_id"] == user_id for t in tasks)


def test_happy_path_delete_task(registered_user, authenticated_token):
    """Test the happy path for deleting a task"""
    user_id = registered_user["id"]
    headers = {"Authorization": f"Bearer {authenticated_token}"}
    
    create_response = client.post(
        "/tasks",
        json={"title": "To Delete", "user_id": user_id},
        headers=headers
    )
    task_id = create_response.json()["id"]
    delete_response = client.delete(
        f"/tasks/{task_id}",
        headers=headers
    )
    assert delete_response.status_code == 204
    get_response = client.get(
        f"/tasks/{task_id}",
        headers=headers
    )
    assert get_response.status_code == 404


def test_multi_user_task_isolation():
    """Test that users' tasks are properly isolated"""
    user1_response = client.post(
        "/auth/register",
        json={
            "name": "User One",
            "email": "user1@example.com",
            "password": "secure_password_123"
        },
    )
    user1_id = user1_response.json()["id"]
    
    login1_response = client.post(
        "/auth/login",
        json={"email": "user1@example.com", "password": "secure_password_123"}
    )
    token1 = login1_response.json()["access_token"]
    
    user2_response = client.post(
        "/auth/register",
        json={
            "name": "User Two",
            "email": "user2@example.com",
            "password": "secure_password_456"
        },
    )
    user2_id = user2_response.json()["id"]
    
    login2_response = client.post(
        "/auth/login",
        json={"email": "user2@example.com", "password": "secure_password_456"}
    )
    token2 = login2_response.json()["access_token"]
    
    headers1 = {"Authorization": f"Bearer {token1}"}
    headers2 = {"Authorization": f"Bearer {token2}"}
    
    task1_response = client.post(
        "/tasks",
        json={"title": "User 1 Task", "user_id": user1_id},
        headers=headers1
    )
    task1_id = task1_response.json()["id"]
    
    task2_response = client.post(
        "/tasks",
        json={"title": "User 2 Task", "user_id": user2_id},
        headers=headers2
    )
    task2_id = task2_response.json()["id"]
    
    user1_tasks = client.get("/tasks", headers=headers1).json()
    assert len(user1_tasks) == 1
    assert user1_tasks[0]["title"] == "User 1 Task"
    
    user2_tasks = client.get("/tasks", headers=headers2).json()
    assert len(user2_tasks) == 1
    assert user2_tasks[0]["title"] == "User 2 Task"
    
    access_response = client.get(
        f"/tasks/{task1_id}",
        headers=headers2
    )
    assert access_response.status_code == 403


def test_happy_path_token_refresh_workflow(authenticated_token):
    """Test the token refresh workflow"""
    old_token = authenticated_token
    headers = {"Authorization": f"Bearer {old_token}"}
    
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 200
    
    refresh_response = client.post(
        "/auth/refresh",
        headers=headers
    )
    assert refresh_response.status_code == 200
    new_token = refresh_response.json()["access_token"]
    
    assert new_token != old_token
   
    new_headers = {"Authorization": f"Bearer {new_token}"}
    response = client.get("/auth/me", headers=new_headers)
    assert response.status_code == 200