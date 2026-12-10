
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

CONVERSATION_FILE = Path("data") / "conversations.jsonl"


def cleanup_expired_conversations(
    retention_days: int = 30,
    file_path: Path = CONVERSATION_FILE,
    now: datetime | None = None,
) -> int:
    """
    Remove conversation records older than retention_days.

    Each JSONL record must contain a timestamp field.
    Returns the number of deleted records.
    """
    if retention_days < 1:
        raise ValueError("retention_days must be at least 1.")

    if not file_path.exists():
        return 0

    current_time = now or datetime.now(UTC)

    if current_time.tzinfo is None:
        raise ValueError("now must be timezone-aware.")

    cutoff = current_time - timedelta(days=retention_days)

    retained_records = []
    deleted_count = 0

    with file_path.open("r", encoding="utf-8") as conversation_file:
        for line in conversation_file:
            if not line.strip():
                continue

            record = json.loads(line)
            timestamp = datetime.fromisoformat(record["timestamp"])

            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(tzinfo=UTC)

            if timestamp < cutoff:
                deleted_count += 1
            else:
                retained_records.append(record)

    # Write only retained records. Repeating cleanup is safe.
    temporary_file = file_path.with_suffix(file_path.suffix + ".tmp")

    with temporary_file.open("w", encoding="utf-8") as output_file:
        for record in retained_records:
            output_file.write(json.dumps(record) + "\n")

    temporary_file.replace(file_path)

    return deleted_count

if __name__ == "__main__":
    deleted = cleanup_expired_conversations()
    print(f"Deleted expired conversation records: {deleted}")