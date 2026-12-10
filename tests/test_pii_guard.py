
import pytest

from app.privacy.pii_guard import detect_pii, mask_pii


def test_detects_email():
    entities = detect_pii("Contact us at support@example.com")

    assert "EMAIL_ADDRESS" in entities


def test_detects_phone():
    entities = detect_pii("Call +44 7700 900838")

    assert "PHONE_NUMBER" in entities


def test_masks_email():
    masked = mask_pii("Email: support@example.com")

    assert "support@example.com" not in masked
    assert "[EMAIL_ADDRESS]" in masked


def test_masks_phone():
    masked = mask_pii("Phone: +44 7700 900838")

    assert "+44 7700 900838" not in masked
    assert "[PHONE_NUMBER]" in masked


def test_rejects_non_string_input():
    with pytest.raises(TypeError):
        mask_pii(None)


def test_detection_does_not_return_sensitive_values():
    entities = detect_pii("support@example.com")

    assert all(isinstance(entity, str) for entity in entities)
    assert "support@example.com" not in entities
