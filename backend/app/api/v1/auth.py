"""Auth router: register, login, refresh, logout."""
from fastapi import APIRouter

from app.api.deps import DBSession
from app.schemas.schemas import LoginRequest, MessageResponse, RefreshRequest, RegisterRequest, TokenResponse
from app.services.auth_service import login_user, refresh_access, register_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(req: RegisterRequest, db: DBSession):
    """Register a new farmer or buyer account."""
    return await register_user(req, db)


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, db: DBSession):
    """Authenticate and receive JWT tokens."""
    return await login_user(req, db)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(req: RefreshRequest, db: DBSession):
    """Exchange a valid refresh token for a new access token."""
    return await refresh_access(req.refresh_token, db)


@router.post("/logout", response_model=MessageResponse)
async def logout():
    """Client-side token invalidation — instruct client to discard tokens."""
    return {"message": "Logged out successfully. Please discard your tokens."}
