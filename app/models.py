"""Pydantic models for request/response validation."""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# --- Enums ---

class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


# --- User models ---

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_]+$")
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    created_at: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    username: str
    password: str


# --- Todo models ---

class TodoCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    priority: Priority = Priority.medium
    due_date: Optional[str] = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")


class TodoUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    completed: Optional[bool] = None
    priority: Optional[Priority] = None
    due_date: Optional[str] = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")


class TodoResponse(BaseModel):
    id: int
    title: str
    description: str
    completed: bool
    priority: str
    due_date: Optional[str]
    user_id: int
    created_at: str
    updated_at: str


class PaginatedTodoResponse(BaseModel):
    items: list[TodoResponse]
    total: int
    page: int
    page_size: int
    pages: int


# --- Error model ---

class ErrorResponse(BaseModel):
    detail: str
