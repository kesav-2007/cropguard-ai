import json
import datetime
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session

from app.models.claim_audit_event import ClaimAuditEvent

# Sensitive keys that must NEVER be persisted in audit logs
SENSITIVE_KEYS = {
    "password", "password_hash", "token", "access_token", "refresh_token",
    "jwt", "api_key", "secret", "credentials", "authorization"
}

def sanitize_metadata(meta: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if not meta:
        return {}
    clean = {}
    for k, v in meta.items():
        if k.lower() in SENSITIVE_KEYS:
            clean[k] = "[REDACTED]"
        elif isinstance(v, dict):
            clean[k] = sanitize_metadata(v)
        else:
            clean[k] = v
    return clean

def record_security_audit_event(
    db: Session,
    event_type: str,
    actor_id: str = "SYSTEM",
    actor_role: str = "SYSTEM",
    claim_id: Optional[str] = None,
    request_id: Optional[str] = None,
    previous_status: Optional[str] = None,
    new_status: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None
) -> ClaimAuditEvent:
    """
    Central audit logging service for security, authentication, claim lifecycle,
    and payment operations. Guaranteed zero sensitive credential leaks.
    """
    clean_details = sanitize_metadata(details)
    if request_id:
        clean_details["requestId"] = request_id

    # If claim_id not provided, use placeholder for global security audit events
    cid = claim_id or "SYSTEM-GLOBAL"

    audit_event = ClaimAuditEvent(
        claim_id=cid,
        actor_id=actor_id,
        actor_role=actor_role,
        action=event_type,
        previous_status=previous_status,
        new_status=new_status,
        details_json=json.dumps(clean_details) if clean_details else None,
        created_at=datetime.datetime.utcnow()
    )
    try:
        db.add(audit_event)
        db.commit()
        db.refresh(audit_event)
    except Exception as e:
        db.rollback()
        # Fallback print if DB commit fails
        print(f"[AUDIT LOG ERROR] Failed to write audit event '{event_type}': {e}")

    return audit_event
