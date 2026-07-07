import logging
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.database import Base, engine
from app.middleware import RequestLoggingMiddleware
from app.routes import users, tasks

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Task Management API",
    description="A REST API for managing users and tasks",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(RequestLoggingMiddleware)

app.include_router(users.router)
app.include_router(tasks.router)


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "Task Management API",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    """Handle ValueError exceptions"""
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)},
    )
