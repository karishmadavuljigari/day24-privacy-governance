
import json
from datetime import UTC, datetime, timedelta

import pytest

from app.privacy.retention import cleanup_expired_conversations


def test_deletes_expired_records_and_preserves_recent_records(tmp_path):
    file_path = tmp_path / "conversations.jsonl"
    now = datetime.now(UTC)

    old_record = {
        "timestamp": (now - timedelta(days=40)).isoformat(),
        "message": "old",
    }

    recent_record = {
        "timestamp": (now - timedelta(days=2)).isoformat(),
        "message": "recent",
    }

    file_path.write_text(
        json.dumps(old_record) + "\n" + json.dumps(recent_record) + "\n",
        encoding="utf-8",
    )

    deleted = cleanup_expired_conversations(30, file_path, now)

    remaining = [
        json.loads(line)
        for line in file_path.read_text(encoding="utf-8").splitlines()
    ]

    assert deleted == 1
    assert len(remaining) == 1
    assert remaining[0]["message"] == "recent"


def test_cleanup_is_safe_to_rerun(tmp_path):
    file_path = tmp_path / "conversations.jsonl"
    now = datetime.now(UTC)

    record = {
        "timestamp": (now - timedelta(days=40)).isoformat(),
    }

    file_path.write_text(json.dumps(record) + "\n", encoding="utf-8")

    first = cleanup_expired_conversations(30, file_path, now)
    second = cleanup_expired_conversations(30, file_path, now)

    assert first == 1
    assert second == 0


def test_missing_file_returns_zero(tmp_path):
    file_path = tmp_path / "missing.jsonl"

    assert cleanup_expired_conversations(30, file_path) == 0


def test_rejects_invalid_retention_period(tmp_path):
    with pytest.raises(ValueError):
        cleanup_expired_conversations(0, tmp_path / "conversations.jsonl")


def test_rejects_naive_current_time(tmp_path):
    file_path = tmp_path / "conversations.jsonl"
    file_path.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="timezone-aware"):
        cleanup_expired_conversations(
            30,
            file_path,
            datetime(2026, 12, 10),
        )