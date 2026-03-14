import secrets

import dns.resolver
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.target import Target
from app.utils.domain import normalize_domain


TXT_PREFIX = "aegisscan-verification="


def create_target(db: Session, user_id: int, domain: str) -> Target:
    normalized = normalize_domain(domain)
    existing = db.query(Target).filter(Target.user_id == user_id, Target.domain == normalized).first()
    if existing:
        return existing

    token = secrets.token_urlsafe(24)
    target = Target(user_id=user_id, domain=normalized, verification_token=token)
    db.add(target)
    db.commit()
    db.refresh(target)
    return target


def verify_target_ownership(db: Session, target: Target) -> tuple[bool, str]:
    try:
        answers = dns.resolver.resolve(target.domain, "TXT")
    except Exception:
        return False, "DNS TXT record not found yet"

    expected = f"{TXT_PREFIX}{target.verification_token}"
    for record in answers:
        txt_value = "".join(part.decode() if isinstance(part, bytes) else str(part) for part in record.strings)
        if txt_value == expected:
            target.is_verified = True
            db.commit()
            return True, "Domain verified"

    return False, "Verification TXT token mismatch"


def require_verified_target(target: Target) -> None:
    if not target.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Target not verified. Add DNS TXT record before scanning.",
        )
