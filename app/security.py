import base64
import hashlib
import hmac
import secrets
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from cryptography.fernet import Fernet, InvalidToken

from app.config import settings

ph = PasswordHasher()


def hash_password(password: str) -> str:
    return ph.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return ph.verify(password_hash, password)
    except VerifyMismatchError:
        return False


def generate_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def hash_ip(ip: str | None) -> str | None:
    if not ip:
        return None
    digest = hmac.new(settings.session_secret.encode("utf-8"), ip.encode("utf-8"), hashlib.sha256)
    return digest.hexdigest()


def _kek_fernet() -> Fernet:
    raw = base64.urlsafe_b64decode(settings.master_key_b64.encode("utf-8"))
    if len(raw) != 32:
        raise ValueError("MASTER_KEY_B64 must decode to 32 bytes.")
    return Fernet(base64.urlsafe_b64encode(raw))


def encrypt_note(plaintext: str) -> tuple[str, str, str]:
    dek = Fernet.generate_key()
    dek_fernet = Fernet(dek)
    ciphertext = dek_fernet.encrypt(plaintext.encode("utf-8")).decode("utf-8")
    wrapped_dek = _kek_fernet().encrypt(dek).decode("utf-8")
    return ciphertext, wrapped_dek, settings.active_key_id


def decrypt_note(ciphertext: str, wrapped_dek: str) -> str:
    try:
        dek = _kek_fernet().decrypt(wrapped_dek.encode("utf-8"))
        plaintext = Fernet(dek).decrypt(ciphertext.encode("utf-8"))
        return plaintext.decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Failed to decrypt note.") from exc


def sign_session(user_id: str) -> str:
    payload = base64.urlsafe_b64encode(user_id.encode("utf-8")).decode("utf-8").rstrip("=")
    sig = hmac.new(settings.session_secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}.{sig}"


def verify_session(cookie_value: str | None) -> str | None:
    if not cookie_value or "." not in cookie_value:
        return None
    payload, sig = cookie_value.rsplit(".", 1)
    expected = hmac.new(settings.session_secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    padded = payload + "=" * (-len(payload) % 4)
    try:
        return base64.urlsafe_b64decode(padded.encode("utf-8")).decode("utf-8")
    except Exception:
        return None
    from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

_password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _password_hasher.hash(password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    try:
        return _password_hasher.verify(password_hash, plain_password)
    except VerifyMismatchError:
        return False
    
    