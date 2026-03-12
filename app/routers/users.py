"""User registration and login endpoints."""

from fastapi import APIRouter, HTTPException, status

from ..auth import create_access_token, hash_password, verify_password
from ..database import get_db
from ..models import LoginRequest, Token, UserCreate, UserResponse

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: UserCreate):
    """Register a new user."""
    with get_db() as conn:
        # Check if username or email already taken
        existing = conn.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?",
            (user.username, user.email),
        ).fetchone()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username or email already registered",
            )

        hashed = hash_password(user.password)
        cursor = conn.execute(
            "INSERT INTO users (username, email, hashed_password) VALUES (?, ?, ?)",
            (user.username, user.email, hashed),
        )
        new_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM users WHERE id = ?", (new_id,)).fetchone()

    return UserResponse(
        id=row["id"],
        username=row["username"],
        email=row["email"],
        created_at=row["created_at"],
    )


@router.post("/login", response_model=Token)
def login(req: LoginRequest):
    """Login and get JWT access token."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username = ?", (req.username,)
        ).fetchone()

    if row is None or not verify_password(req.password, row["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    token = create_access_token(user_id=row["id"], username=row["username"])
    return Token(access_token=token)
