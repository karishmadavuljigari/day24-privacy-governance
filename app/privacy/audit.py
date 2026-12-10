
import json
import logging
import uuid
from datetime import UTC, datetime
from pathlib import Path

from app.privacy.pii_guard import detect_pii, mask_pii

AUDIT_LOG_PATH = Path("data") / "privacy_audit.jsonl"

logger = logging.getLogger("privacy_audit")


def record_audit_event(
    event_type: str,
    user_ref: str,
    text: str,
) -> dict:
    """
    Write a privacy-safe audit event.

    Never store the original text, email addresses,
    phone numbers, or other detected PII values.
    """
    if not isinstance(event_type, str) or not event_type.strip():
        raise ValueError("event_type must be a non-empty string.")

    if not isinstance(user_ref, str) or not user_ref.strip():
        raise ValueError("user_ref must be a non-empty string.")

    if not isinstance(text, str):
        raise TypeError("text must be a string.")

    entities = detect_pii(text)
    safe_event_type = mask_pii(event_type.strip())
    safe_user_ref = mask_pii(user_ref.strip())
    metadata_entities = (
        detect_pii(event_type) + detect_pii(user_ref)
    )
    entities = sorted(set(entities + metadata_entities))

    event = {
        "event_id": str(uuid.uuid4()),
        "timestamp": datetime.now(UTC).isoformat(),
        "event_type": safe_event_type,
        "user_ref": safe_user_ref,
        "pii_detected": bool(entities),
        "pii_entity_types": entities,
    }

    AUDIT_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    with AUDIT_LOG_PATH.open("a", encoding="utf-8") as audit_file:
        audit_file.write(json.dumps(event) + "\n")

    # Log only the event ID and event type, never the original text.
    logger.info(
        "Privacy audit event recorded: id=%s type=%s",
        event["event_id"],
        event["event_type"],
    )

    return event
