"""FastAPI application entry point."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .database import init_db
from .routers import todos, users

app = FastAPI(
    title="Todo API",
    description="多用户待办事项 RESTful API 服务",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Include routers
app.include_router(users.router)
app.include_router(todos.router)


@app.on_event("startup")
def startup():
    """Initialize database on startup."""
    init_db()


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all error handler for unified error response format."""
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"},
    )


@app.get("/", tags=["Health"])
def root():
    """Health check endpoint."""
    return {"status": "ok", "service": "Todo API", "version": "1.0.0"}
