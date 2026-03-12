"""Application configuration."""

import os

# JWT settings
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production-abc123xyz")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./todo.db")
