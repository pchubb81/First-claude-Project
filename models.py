"""Data models and schemas."""
import re
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator
from enum import Enum

class TaskStatus(str, Enum):
    """Task status enumeration."""
    TODO = "todo"
    IN_PROGRESS = "in-progress"
    DONE = "done"

class UserRegisterRequest(BaseModel):
    """User registration request."""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=12, max_length=128)

    @field_validator('password')
    @classmethod
    def validate_password_strength(cls, v):
        """Validate password meets security requirements."""
        # Minimum length
        if len(v) < 12:
            raise ValueError('Password must be at least 12 characters long')

        # Require uppercase letter
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')

        # Require lowercase letter
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')

        # Require digit
        if not re.search(r'[0-9]', v):
            raise ValueError('Password must contain at least one digit (0-9)')

        # Require special character
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character (!@#$%^&*)')

        # Reject common weak passwords
        common_passwords = {
            'password', 'qwerty', 'letmein', 'welcome', '123456',
            'admin', 'login', 'passpass', 'welcome123'
        }
        if v.lower() in common_passwords:
            raise ValueError('This password is too common. Please choose a stronger password.')

        return v

class UserLoginRequest(BaseModel):
    """User login request."""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator('username')
    @classmethod
    def validate_username_format(cls, v):
        """Validate username contains only allowed characters."""
        if not re.match(r'^[a-zA-Z0-9._-]+$', v):
            raise ValueError('Username can only contain letters, numbers, underscore, hyphen, and dots')
        return v

class TaskCreate(BaseModel):
    """Task creation request."""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)

class TaskUpdate(BaseModel):
    """Task update request."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    status: Optional[TaskStatus] = None

class TaskResponse(BaseModel):
    """Task response model."""
    id: str
    user_id: str
    title: str
    description: Optional[str]
    status: TaskStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class UserResponse(BaseModel):
    """User response model."""
    user_id: str
    username: str
    created_at: datetime

    class Config:
        from_attributes = True
