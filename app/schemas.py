from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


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
    password: str = Field(..., min_length=8, description="User password (min 8 chars)")


class UserLogin(BaseModel):
    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., description="User password")


class User(UserBase):
    id: int
    role: str
    created_at: datetime

    class Config:
        from_attributes = True


class UserWithTasks(User):
    tasks: List[Task] = []

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str
    user: User


class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[int] = None
    role: Optional[str] = None
