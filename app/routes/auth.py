from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import AuditLog, User
from app.security import (
    hash_ip,
    hash_password,
    sign_session,
    verify_password,
    verify_session,
)

router = APIRouter(prefix="/auth", tags=["auth"])
SESSION_COOKIE = "vaultshare_session"


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    cookie_val = request.cookies.get(SESSION_COOKIE)
    user_id = verify_session(cookie_val)
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session.")
    return user


class AuthPayload(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


def _client_ip(request: Request) -> str | None:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else None


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: AuthPayload, request: Request, response: Response, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered.")

    user = User(email=email, password_hash=hash_password(payload.password))
    db.add(user)
    db.flush()

    db.add(
        AuditLog(
            note_id=None,
            actor_type="sender",
            action="register",
            ip_hash=hash_ip(_client_ip(request)),
        )
    )
    db.commit()
    db.refresh(user)

    token = sign_session(user.id)
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        samesite="lax",
        path="/",
    )
    return {"id": user.id, "email": user.email}


@router.post("/login")
def login(payload: AuthPayload, request: Request, response: Response, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials.")

    db.add(
        AuditLog(
            note_id=None,
            actor_type="sender",
            action="login",
            ip_hash=hash_ip(_client_ip(request)),
        )
    )
    db.commit()

    token = sign_session(user.id)
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        samesite="lax",
        path="/",
    )
    return {"id": user.id, "email": user.email}


@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    user_id = verify_session(request.cookies.get(SESSION_COOKIE))
    if user_id:
        db.add(
            AuditLog(
                note_id=None,
                actor_type="sender",
                action="logout",
                ip_hash=hash_ip(_client_ip(request)),
            )
        )
        db.commit()
    response.delete_cookie(key=SESSION_COOKIE, path="/")
    return {"status": "logged_out"}


@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    return {"id": current_user.id, "email": current_user.email}