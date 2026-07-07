from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List


class TaskBase(BaseModel):
    title: str = Field(..., min_length=3, description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    completed: bool = Field(False, description="Task completion status")


class TaskCreate(TaskBase):
    user_id: int = Field(..., description="User ID")


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3)
    description: Optional[str] = None
    completed: Optional[bool] = None


class Task(TaskBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class UserBase(BaseModel):
    name: str = Field(..., min_length=1, description="User name")
    email: EmailStr = Field(..., description="User email")


class UserCreate(UserBase):
    pass


class User(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class UserWithTasks(User):
    tasks: List[Task] = []

    class Config:
        from_attributes = True
