from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from . import models, schemas
from .auth import AuthService


class UserCRUD:
    @staticmethod
    def create_user(db: Session, user: schemas.UserCreate) -> models.User:
        """Create a new user with hashed password"""
        password_hash = AuthService.hash_password(user.password)
        db_user = models.User(
            name=user.name, 
            email=user.email, 
            password_hash=password_hash,
            role="user"
        )
        db.add(db_user)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            raise ValueError("Email already registered")
        db.refresh(db_user)
        return db_user

    @staticmethod
    def get_user(db: Session, user_id: int = None, email: str = None) -> models.User | None:
        """Get user by ID or email"""
        if user_id:
            return db.query(models.User).filter(models.User.id == user_id).first()
        elif email:
            return db.query(models.User).filter(models.User.email == email).first()
        return None

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> models.User | None:
        """Get user by email"""
        return db.query(models.User).filter(models.User.email == email).first()

    @staticmethod
    def get_all_users(db: Session, skip: int = 0, limit: int = 100) -> list[models.User]:
        """Get all users with pagination"""
        return db.query(models.User).offset(skip).limit(limit).all()

    @staticmethod
    def get_user_tasks(db: Session, user_id: int) -> list[models.Task]:
        """Get all tasks for a specific user"""
        return db.query(models.Task).filter(models.Task.user_id == user_id).all()

    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> models.User | None:
        """Authenticate user by email and password"""
        user = UserCRUD.get_user_by_email(db, email)
        if not user:
            return None
        if not AuthService.verify_password(password, user.password_hash):
            return None
        return user


class TaskCRUD:
    @staticmethod
    def create_task(db: Session, task: schemas.TaskCreate) -> models.Task:
        """Create a new task"""
        db_task = models.Task(
            title=task.title,
            description=task.description,
            completed=task.completed,
            user_id=task.user_id,
        )
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        return db_task

    @staticmethod
    def get_task(db: Session, task_id: int) -> models.Task | None:
        """Get task by ID"""
        return db.query(models.Task).filter(models.Task.id == task_id).first()

    @staticmethod
    def get_all_tasks(db: Session, skip: int = 0, limit: int = 100) -> list[models.Task]:
        """Get all tasks with pagination"""
        return db.query(models.Task).offset(skip).limit(limit).all()
    @staticmethod
    def get_tasks_by_user(
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[models.Task]:
        """Get all tasks for a specific user"""
        return (
            db.query(models.Task)
            .filter(models.Task.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .all()
        )  

    @staticmethod
    def update_task(
        db: Session, task_id: int, task_update: schemas.TaskUpdate
    ) -> models.Task | None:
        """Update a task"""
        db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
        if not db_task:
            return None

        update_data = task_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_task, key, value)

        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        return db_task

    @staticmethod
    def delete_task(db: Session, task_id: int) -> bool:
        """Delete a task"""
        db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
        if not db_task:
            return False

        db.delete(db_task)
        db.commit()
        return True