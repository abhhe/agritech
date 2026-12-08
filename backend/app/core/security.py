"""Security utilities: password hashing, signed tokens, and persistent DB rate limiting."""

import base64
import hashlib
import hmac
import secrets
import time
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import get_db
from app.models.entities import RateLimitRecord, RevokedToken


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"{salt}${base64.b64encode(digest).decode('ascii')}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, expected_b64 = stored_hash.split("$", 1)
    except ValueError:
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    actual_b64 = base64.b64encode(digest).decode("ascii")
    return hmac.compare_digest(actual_b64, expected_b64)


def create_session_token(user_id: int, username: str, role: str = "farmer") -> str:
    settings = get_settings()
    exp = int(time.time()) + 86400 * 7
    payload = f"{user_id}:{username}:{role}:{exp}"
    sig = hmac.new(settings.SECRET_KEY.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    raw = f"{payload}:{sig}".encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii")


def verify_session_token(token: str) -> dict[str, str | int] | None:
    settings = get_settings()
    try:
        decoded = base64.urlsafe_b64decode(token.encode("ascii")).decode("utf-8")
        parts = decoded.split(":")
        if len(parts) == 5:
            user_id_s, username, role, exp_s, sig = parts
            payload = f"{user_id_s}:{username}:{role}:{exp_s}"
        elif len(parts) == 4:
            user_id_s, username, exp_s, sig = parts
            role = "farmer"
            payload = f"{user_id_s}:{username}:{exp_s}"
        else:
            return None
        expected_sig = hmac.new(
            settings.SECRET_KEY.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256
        ).hexdigest()
        if not hmac.compare_digest(sig, expected_sig):
            return None
        if int(exp_s) < int(time.time()):
            return None
        return {"user_id": int(user_id_s), "username": username, "role": role}
    except Exception:
        return None


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def revoke_token(token: str, db: Session) -> None:
    th = _hash_token(token)
    if not db.query(RevokedToken).filter(RevokedToken.token_hash == th).first():
        db.add(RevokedToken(token_hash=th))
        db.commit()


def is_token_revoked(token: str, db: Session) -> bool:
    th = _hash_token(token)
    return db.query(RevokedToken).filter(RevokedToken.token_hash == th).first() is not None


def check_rate_limit(request: Request, db: Session = Depends(get_db)) -> None:
    """Persistent sliding-window rate limiter backed by SQLite/PostgreSQL."""
    settings = get_settings()
    ip = request.client.host if request.client else "unknown"
    now = time.time()
    window_start = now - 60.0

    # Prune expired timestamps for this IP
    db.query(RateLimitRecord).filter(
        RateLimitRecord.ip == ip,
        RateLimitRecord.requested_at < window_start,
    ).delete(synchronize_session=False)

    recent_count = (
        db.query(RateLimitRecord)
        .filter(RateLimitRecord.ip == ip, RateLimitRecord.requested_at >= window_start)
        .count()
    )
    if recent_count >= settings.RATE_LIMIT_PER_MIN:
        db.commit()
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please wait a moment and try again.",
        )

    db.add(RateLimitRecord(ip=ip, requested_at=now))
    db.commit()
