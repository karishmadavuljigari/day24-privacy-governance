
import json

import pytest

from app.privacy import audit


def test_audit_records_pii_metadata_without_sensitive_values(tmp_path, monkeypatch):
    log_file = tmp_path / "audit.jsonl"
    monkeypatch.setattr(audit, "AUDIT_LOG_PATH", log_file)

    email = "private@example.com"
    phone = "+44 7700 900838"

    event = audit.record_audit_event(
        "input_check",
        "USER001",
        f"Contact {email} at {phone}",
    )

    saved = json.loads(log_file.read_text(encoding="utf-8").strip())

    assert event["pii_detected"] is True
    assert "EMAIL_ADDRESS" in event["pii_entity_types"]
    assert "PHONE_NUMBER" in event["pii_entity_types"]

    assert email not in json.dumps(saved)
    assert phone not in json.dumps(saved)


def test_audit_rejects_empty_user_reference():
    with pytest.raises(ValueError):
        audit.record_audit_event("input_check", "", "Hello")


def test_audit_rejects_non_string_text():
    with pytest.raises(TypeError):
        audit.record_audit_event("input_check", "USER001", None)


def test_audit_creates_unique_event_ids(tmp_path, monkeypatch):
    monkeypatch.setattr(
        audit,
        "AUDIT_LOG_PATH",
        tmp_path / "audit.jsonl",
    )

    first = audit.record_audit_event("input_check", "USER001", "Hello")
    second = audit.record_audit_event("input_check", "USER001", "Hello")

    assert first["event_id"] != second["event_id"]

def test_audit_masks_pii_in_metadata(tmp_path, monkeypatch):
    log_file = tmp_path / "audit.jsonl"
    monkeypatch.setattr(audit, "AUDIT_LOG_PATH", log_file)

    event = audit.record_audit_event(
        "input_check_private@example.com",
        "+44 7700 900838",
        "Hello",
    )

    saved = log_file.read_text(encoding="utf-8")

    assert "private@example.com" not in saved
    assert "+44 7700 900838" not in saved
    assert "[EMAIL_ADDRESS]" in event["event_type"]
    assert "[PHONE_NUMBER]" in event["user_ref"]
    assert "EMAIL_ADDRESS" in event["pii_entity_types"]
    assert "PHONE_NUMBER" in event["pii_entity_types"]
