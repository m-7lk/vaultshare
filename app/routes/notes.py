from datetime import datetime, timedelta, timezone
import re
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import and_, or_, update
from sqlalchemy.orm import Session

from app.models import AuditLog, Note, User
from app.routes.auth import _client_ip, get_current_user, get_db
from app.security import (
    decrypt_note,
    encrypt_note,
    generate_token,
    hash_ip,
    hash_password,
    hash_token,
    verify_password,
)

router = APIRouter(tags=["notes"])

MIN_TTL_MINUTES = 10
MAX_TTL_MINUTES = 7 * 24 * 60


def _as_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _classify_sensitivity(plaintext: str) -> str:
    text = plaintext.lower()
    high_patterns = [
        r"\bapi[_-]?key\b",
        r"\bsecret[_-]?key\b",
        r"-----begin (rsa|ec|openssh|dsa)? ?private key-----",
        r"\bssh-rsa\b",
        r"\bpassword\s*[:=]",
        r"\bBearer\s+[A-Za-z0-9\-._~+/]+=*",
    ]
    if any(re.search(pat, plaintext if "BEGIN" in pat else text) for pat in high_patterns):
        return "high"

    sensitive_keywords = ("token", "credential", "otp", "pin", "seed", "mnemonic", "ssn", "iban")
    if any(k in text for k in sensitive_keywords):
        return "elevated"
    return "standard"


class CreateNoteRequest(BaseModel):
    content: str = Field(min_length=1, max_length=5000)
    expires_in_minutes: int = Field(default=60, ge=MIN_TTL_MINUTES, le=MAX_TTL_MINUTES)
    passphrase: str | None = Field(default=None, min_length=4, max_length=128)


class RedeemNoteRequest(BaseModel):
    passphrase: str | None = Field(default=None, max_length=128)


@router.post("/notes", status_code=status.HTTP_201_CREATED)
def create_note(
    payload: CreateNoteRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=payload.expires_in_minutes)

    raw_token = generate_token()
    token_hash = hash_token(raw_token)
    ciphertext, wrapped_dek, key_id = encrypt_note(payload.content)
    sensitivity = _classify_sensitivity(payload.content)
    passphrase_hash = hash_password(payload.passphrase) if payload.passphrase else None

    note = Note(
        owner_id=current_user.id,
        token_hash=token_hash,
        ciphertext=ciphertext,
        wrapped_dek=wrapped_dek,
        key_id=key_id,
        passphrase_hash=passphrase_hash,
        sensitivity=sensitivity,
        expires_at=expires_at,
    )
    db.add(note)
    db.flush()

    db.add(
        AuditLog(
            note_id=note.id,
            actor_type="sender",
            action="create",
            ip_hash=hash_ip(_client_ip(request)),
        )
    )
    db.commit()
    db.refresh(note)

    return {
        "id": note.id,
        "token": raw_token,
        "sensitivity": note.sensitivity,
        "expires_at": _as_utc(note.expires_at).isoformat(),
        "requires_passphrase": bool(note.passphrase_hash),
    }


@router.get("/notes/{token}/meta")
def note_meta(token: str, request: Request, db: Session = Depends(get_db)):
    token_hash = hash_token(token)
    note = db.query(Note).filter(Note.token_hash == token_hash).first()
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found.")

    now = datetime.now(timezone.utc)
    expires_at = _as_utc(note.expires_at)
    expired = expires_at <= now if expires_at else True
    status_label = (
        "revoked"
        if note.revoked_at
        else ("consumed" if note.consumed_at else ("expired" if expired else "available"))
    )

    db.add(
        AuditLog(
            note_id=note.id,
            actor_type="recipient",
            action="preview",
            ip_hash=hash_ip(_client_ip(request)),
        )
    )
    db.commit()

    return {
        "id": note.id,
        "status": status_label,
        "sensitivity": note.sensitivity,
        "expires_at": expires_at.isoformat() if expires_at else None,
        "requires_passphrase": bool(note.passphrase_hash),
    }


@router.post("/notes/{token}/redeem")
def redeem_note(token: str, payload: RedeemNoteRequest, request: Request, db: Session = Depends(get_db)):
    token_hash = hash_token(token)
    note = db.query(Note).filter(Note.token_hash == token_hash).first()
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found.")

    now = datetime.now(timezone.utc)
    ip_hash = hash_ip(_client_ip(request))
    expires_at = _as_utc(note.expires_at)

    if note.revoked_at is not None:
        db.add(AuditLog(note_id=note.id, actor_type="recipient", action="redeem_denied_revoked", ip_hash=ip_hash))
        db.commit()
        raise HTTPException(status_code=status.HTTP_410_GONE, detail="Note has been revoked.")

    if expires_at is None or expires_at <= now:
        db.add(AuditLog(note_id=note.id, actor_type="recipient", action="redeem_denied_expired", ip_hash=ip_hash))
        db.commit()
        raise HTTPException(status_code=status.HTTP_410_GONE, detail="Note has expired.")

    if note.consumed_at is not None:
        db.add(AuditLog(note_id=note.id, actor_type="recipient", action="redeem_conflict", ip_hash=ip_hash))
        db.commit()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Note has already been redeemed.")

    if note.passphrase_hash:
        if not payload.passphrase or not verify_password(payload.passphrase, note.passphrase_hash):
            db.add(AuditLog(note_id=note.id, actor_type="recipient", action="redeem_bad_passphrase", ip_hash=ip_hash))
            db.commit()
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid passphrase.")

    stmt = (
        update(Note)
        .where(
            and_(
                Note.id == note.id,
                Note.consumed_at.is_(None),
                Note.revoked_at.is_(None),
                Note.expires_at > now,
            )
        )
        .values(consumed_at=now)
        .execution_options(synchronize_session=False)
    )
    result = db.execute(stmt)
    if result.rowcount != 1:
        db.rollback()
        db.add(AuditLog(note_id=note.id, actor_type="recipient", action="redeem_conflict", ip_hash=ip_hash))
        db.commit()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Note has already been redeemed.")

    plaintext = decrypt_note(note.ciphertext, note.wrapped_dek)
    db.add(AuditLog(note_id=note.id, actor_type="recipient", action="redeem_success", ip_hash=ip_hash))
    db.commit()

    return {
        "id": note.id,
        "content": plaintext,
        "sensitivity": note.sensitivity,
        "consumed_at": now.isoformat(),
    }


@router.get("/owner/notes")
def owner_notes(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    notes = (
        db.query(Note)
        .filter(Note.owner_id == current_user.id)
        .order_by(Note.created_at.desc())
        .all()
    )
    items = []
    for n in notes:
        created_at = _as_utc(n.created_at)
        expires_at = _as_utc(n.expires_at)
        consumed_at = _as_utc(n.consumed_at)
        revoked_at = _as_utc(n.revoked_at)
        expired = expires_at <= now if expires_at else True
        state = "revoked" if revoked_at else ("consumed" if consumed_at else ("expired" if expired else "active"))
        items.append(
            {
                "id": n.id,
                "status": state,
                "sensitivity": n.sensitivity,
                "requires_passphrase": bool(n.passphrase_hash),
                "created_at": created_at.isoformat() if created_at else None,
                "expires_at": expires_at.isoformat() if expires_at else None,
                "consumed_at": consumed_at.isoformat() if consumed_at else None,
                "revoked_at": revoked_at.isoformat() if revoked_at else None,
            }
        )
    return {"notes": items}


@router.post("/notes/{note_id}/revoke")
def revoke_note(
    note_id: str,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    note = db.query(Note).filter(and_(Note.id == note_id, Note.owner_id == current_user.id)).first()
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found.")

    now = datetime.now(timezone.utc)
    ip_hash = hash_ip(_client_ip(request))

    if note.consumed_at is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Note has already been consumed.")

    if note.revoked_at is None:
        stmt = (
            update(Note)
            .where(and_(Note.id == note.id, Note.revoked_at.is_(None), Note.consumed_at.is_(None)))
            .values(revoked_at=now)
            .execution_options(synchronize_session=False)
        )
        res = db.execute(stmt)
        if res.rowcount == 1:
            db.add(AuditLog(note_id=note.id, actor_type="sender", action="revoke", ip_hash=ip_hash))
            db.commit()

    revoked_at = _as_utc(note.revoked_at) or now
    return {"id": note.id, "status": "revoked", "revoked_at": revoked_at.isoformat()}


@router.get("/owner/audit")
def owner_audit(
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    safe_limit = max(1, min(limit, 500))
    rows = (
        db.query(AuditLog)
        .outerjoin(Note, AuditLog.note_id == Note.id)
        .filter(or_(Note.owner_id == current_user.id, AuditLog.note_id.is_(None)))
        .order_by(AuditLog.created_at.desc())
        .limit(safe_limit)
        .all()
    )
    return {
        "logs": [
            {
                "id": r.id,
                "note_id": r.note_id,
                "actor_type": r.actor_type,
                "action": r.action,
                "ip_hash": r.ip_hash,
                "created_at": _as_utc(r.created_at).isoformat() if r.created_at else None,
            }
            for r in rows
        ]
    }