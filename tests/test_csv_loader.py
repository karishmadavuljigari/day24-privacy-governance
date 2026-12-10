import csv

import pytest

from app import csv_loader
from app.csv_loader import load_orders


def create_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "order_id",
                "customer_email",
                "phone",
                "amount",
                "order_date",
                "status",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)


def test_loader_blocks_when_reject_share_exceeds_threshold(tmp_path):
    csv_file = tmp_path / "orders.csv"

    create_csv(csv_file, [
        {
            "order_id": "",
            "customer_email": "",
            "phone": "",
            "amount": "",
            "order_date": "",
            "status": "",
        }
    ])

    result = load_orders(
        csv_path=csv_file,
        database_url="not-used",
        max_reject_share=0.20,
    )

    assert result["status"] == "blocked"
    assert result["inserted_rows"] == 0


def test_loader_rejects_invalid_threshold():
    with pytest.raises(ValueError):
        load_orders(max_reject_share=1.5)

def test_blocked_import_saves_reports(tmp_path, monkeypatch):
    csv_file = tmp_path / "orders.csv"
    reject_file = tmp_path / "rejected.jsonl"
    report_file = tmp_path / "report.json"

    create_csv(csv_file, [
        {
            "order_id": "",
            "customer_email": "",
            "phone": "",
            "amount": "",
            "order_date": "",
            "status": "",
        }
    ])

    monkeypatch.setattr(csv_loader, "REJECT_PATH", reject_file)
    monkeypatch.setattr(csv_loader, "REPORT_PATH", report_file)

    result = csv_loader.load_orders(
        csv_path=csv_file,
        database_url="not-used",
        max_reject_share=0.20,
    )

    assert result["status"] == "blocked"
    assert reject_file.exists()
    assert report_file.exists()
    assert result["rejection_reasons"]["missing_order_id"] == 1