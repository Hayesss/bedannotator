from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user
from app.auth.passwords import verify_password
from app.auth.session import clear_session, set_session_user_id
from app.db import get_db
from app.models.user import User
from app.schemas.auth import AuthUserResponse, LoginRequest


router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=AuthUserResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> AuthUserResponse:
    statement = select(User).where(User.username == payload.username, User.is_active.is_(True))
    user = db.execute(statement).scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    set_session_user_id(request, user.id)
    return AuthUserResponse(id=user.id, username=user.username)


@router.get("/me", response_model=AuthUserResponse)
def me(current_user: User = Depends(get_current_user)) -> AuthUserResponse:
    return AuthUserResponse(id=current_user.id, username=current_user.username)


@router.post("/logout")
def logout(request: Request) -> dict[str, str]:
    clear_session(request)
    return {"status": "ok"}
