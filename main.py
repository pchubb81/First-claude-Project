"""Task Manager API - FastAPI Application."""
import json
import uuid
import os
from datetime import datetime
from pathlib import Path
from typing import List

from fastapi import FastAPI, HTTPException, status, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from auth import verify_token, create_access_token, hash_password, verify_password, TokenData, TokenResponse
from models import (
    UserRegisterRequest, UserLoginRequest, TaskCreate, TaskUpdate,
    TaskResponse, UserResponse, TaskStatus
)

# Initialize app
app = FastAPI(
    title="Task Manager API",
    description="A simple task management API with JWT authentication",
    version="1.0.0"
)

# Configure CORS - Load allowed origins from environment
# Default to localhost for development
allowed_origins_str = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://localhost:5173,http://127.0.0.1:3000"
)
allowed_origins = [origin.strip() for origin in allowed_origins_str.split(",")]

# Add CORS middleware with restricted origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,  # Only specific, trusted origins
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],  # Only necessary methods
    allow_headers=["Content-Type", "Authorization"],  # Only necessary headers
)

# Security headers middleware
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses."""

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)

        # Prevent clickjacking attacks
        response.headers["X-Frame-Options"] = "DENY"

        # Prevent MIME type sniffing
        response.headers["X-Content-Type-Options"] = "nosniff"

        # Enable XSS protection in older browsers
        response.headers["X-XSS-Protection"] = "1; mode=block"

        # Referrer policy to prevent leaking referrer information
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        # Content Security Policy - restrict where content can be loaded from
        response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'"

        # Force HTTPS in production (if not localhost)
        if request.url.hostname not in ["localhost", "127.0.0.1"]:
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

        return response

app.add_middleware(SecurityHeadersMiddleware)

# Data storage (in-memory for this demo)
USERS_FILE = Path("users.json")
TASKS_FILE = Path("tasks.json")

def load_users() -> dict:
    """Load users from file."""
    try:
        if USERS_FILE.exists():
            with open(USERS_FILE, 'r') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading users: {e}")
    return {}

def load_tasks() -> dict:
    """Load tasks from file."""
    try:
        if TASKS_FILE.exists():
            with open(TASKS_FILE, 'r') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading tasks: {e}")
    return {}

def save_users(users: dict) -> None:
    """Save users to file."""
    try:
        with open(USERS_FILE, 'w') as f:
            json.dump(users, f, indent=2)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save user data"
        )

def save_tasks(tasks: dict) -> None:
    """Save tasks to file."""
    try:
        with open(TASKS_FILE, 'w') as f:
            json.dump(tasks, f, indent=2, default=str)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save task data"
        )

# Load initial data
users_db = load_users()
tasks_db = load_tasks()

# ==================== HEALTH CHECK ====================

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

# ==================== AUTHENTICATION ENDPOINTS ====================

@app.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegisterRequest):
    """Register a new user."""
    if user_data.username in users_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )

    user_id = str(uuid.uuid4())
    users_db[user_data.username] = {
        "user_id": user_id,
        "username": user_data.username,
        "password_hash": hash_password(user_data.password),
        "created_at": datetime.utcnow().isoformat()
    }

    save_users(users_db)

    return UserResponse(
        user_id=user_id,
        username=user_data.username,
        created_at=datetime.fromisoformat(users_db[user_data.username]["created_at"])
    )

@app.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLoginRequest):
    """Login user and return JWT token."""
    if credentials.username not in users_db:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    user = users_db[credentials.username]

    if not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    access_token = create_access_token(user["user_id"], user["username"])

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=30 * 60
    )

# ==================== TASK ENDPOINTS ====================

@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate, current_user: TokenData = Depends(verify_token)):
    """Create a new task."""
    task_id = str(uuid.uuid4())
    now = datetime.utcnow()

    new_task = {
        "id": task_id,
        "user_id": current_user.user_id,
        "title": task.title,
        "description": task.description,
        "status": TaskStatus.TODO,
        "created_at": now.isoformat(),
        "updated_at": now.isoformat()
    }

    tasks_db[task_id] = new_task
    save_tasks(tasks_db)

    return TaskResponse(
        id=task_id,
        user_id=current_user.user_id,
        title=task.title,
        description=task.description,
        status=TaskStatus.TODO,
        created_at=now,
        updated_at=now
    )

@app.get("/tasks", response_model=List[TaskResponse])
async def list_tasks(current_user: TokenData = Depends(verify_token)):
    """List all tasks for the current user."""
    try:
        user_tasks = [
            TaskResponse(
                id=task["id"],
                user_id=task["user_id"],
                title=task["title"],
                description=task["description"],
                status=task["status"],
                created_at=datetime.fromisoformat(task["created_at"]),
                updated_at=datetime.fromisoformat(task["updated_at"])
            )
            for task in tasks_db.values()
            if task["user_id"] == current_user.user_id
        ]
        return user_tasks
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve tasks"
        )

@app.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str, current_user: TokenData = Depends(verify_token)):
    """Get a specific task by ID."""
    if task_id not in tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    task = tasks_db[task_id]

    if task["user_id"] != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this task"
        )

    return TaskResponse(
        id=task["id"],
        user_id=task["user_id"],
        title=task["title"],
        description=task["description"],
        status=task["status"],
        created_at=datetime.fromisoformat(task["created_at"]),
        updated_at=datetime.fromisoformat(task["updated_at"])
    )

@app.put("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: str,
    task_update: TaskUpdate,
    current_user: TokenData = Depends(verify_token)
):
    """Update a task."""
    if task_id not in tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    task = tasks_db[task_id]

    if task["user_id"] != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update this task"
        )

    # Update fields if provided
    if task_update.title is not None:
        task["title"] = task_update.title
    if task_update.description is not None:
        task["description"] = task_update.description
    if task_update.status is not None:
        task["status"] = task_update.status

    task["updated_at"] = datetime.utcnow().isoformat()
    save_tasks(tasks_db)

    return TaskResponse(
        id=task["id"],
        user_id=task["user_id"],
        title=task["title"],
        description=task["description"],
        status=task["status"],
        created_at=datetime.fromisoformat(task["created_at"]),
        updated_at=datetime.fromisoformat(task["updated_at"])
    )

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: str, current_user: TokenData = Depends(verify_token)):
    """Delete a task."""
    if task_id not in tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    task = tasks_db[task_id]

    if task["user_id"] != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this task"
        )

    del tasks_db[task_id]
    save_tasks(tasks_db)

    return None

# ==================== ERROR HANDLERS ====================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler."""
    return {
        "error": exc.detail,
        "status_code": exc.status_code
    }
