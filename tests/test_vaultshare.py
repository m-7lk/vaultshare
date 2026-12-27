from datetime import datetime, timedelta, timezone
import uuid
import pytest
from fastapi.testclient import TestClient

from app.db import Base, SessionLocal, engine
from app.main import app
from app.models import Note

client = TestClient(app)


@pytest.fixture(autouse=True)
def _reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def _register_and_login(email: str, password: str = "StrongPass123!"):
    res = client.post("/auth/register", json={"email": email, "password": password})
    assert res.status_code == 201
    return res


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_note_limits_and_one_time_redeem_r02_r05():
    _register_and_login(f"sender1-{uuid.uuid4().hex[:6]}@example.com")

    too_long = client.post("/notes", json={"content": "a" * 5001, "expires_in_minutes": 60})
    assert too_long.status_code == 422

    too_short = client.post("/notes", json={"content": "secret", "expires_in_minutes": 5})
    assert too_short.status_code == 422

    created = client.post(
        "/notes",
        json={"content": "api_key=abc123", "expires_in_minutes": 60, "passphrase": "mypassword"},
    )
    assert created.status_code == 201
    data = created.json()
    token = data["token"]
    assert data["sensitivity"] == "high"
    assert data["requires_passphrase"] is True

    meta = client.get(f"/notes/{token}/meta")
    assert meta.status_code == 200
    assert meta.json()["status"] == "available"

    bad_redeem = client.post(f"/notes/{token}/redeem", json={"passphrase": "wrong"})
    assert bad_redeem.status_code == 403

    ok_redeem = client.post(f"/notes/{token}/redeem", json={"passphrase": "mypassword"})
    assert ok_redeem.status_code == 200
    assert ok_redeem.json()["content"] == "api_key=abc123"

    second_redeem = client.post(f"/notes/{token}/redeem", json={"passphrase": "mypassword"})
    assert second_redeem.status_code == 409


def test_revoke_and_audit_r06():
    _register_and_login(f"sender2-{uuid.uuid4().hex[:6]}@example.com")

    created = client.post("/notes", json={"content": "revoke-me", "expires_in_minutes": 120})
    assert created.status_code == 201
    note_id = created.json()["id"]
    token = created.json()["token"]

    rev = client.post(f"/notes/{note_id}/revoke")
    assert rev.status_code == 200
    assert rev.json()["status"] == "revoked"

    redeem_after_revoke = client.post(f"/notes/{token}/redeem", json={})
    assert redeem_after_revoke.status_code == 410

    audit = client.get("/owner/audit")
    assert audit.status_code == 200
    actions = [row["action"] for row in audit.json()["logs"]]
    assert "create" in actions
    assert "revoke" in actions
    assert "redeem_denied_revoked" in actions


def test_expired_note_returns_410():
    _register_and_login(f"sender3-{uuid.uuid4().hex[:6]}@example.com")

    created = client.post("/notes", json={"content": "expire-me", "expires_in_minutes": 15})
    assert created.status_code == 201
    note_id = created.json()["id"]
    token = created.json()["token"]

    db = SessionLocal()
    try:
        note = db.query(Note).filter(Note.id == note_id).first()
        note.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
        db.commit()
    finally:
        db.close()

    res = client.post(f"/notes/{token}/redeem", json={})
    assert res.status_code == 410