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
    assert "empty_value_shares" in result
    assert "csv_duplicate_rows" in result
    assert "duplicate_rate" in result
    assert "orders_per_day" in result

def test_loader_twice_treats_case_and_spaces_as_duplicates(
    tmp_path, monkeypatch
):
    existing_ids = set()

    class FakeCursor:
        rowcount = 0

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def execute(self, query, params=None):
            if "INSERT INTO orders" in query:
                order_id = params[0]

                if order_id in existing_ids:
                    self.rowcount = 0
                else:
                    existing_ids.add(order_id)
                    self.rowcount = 1

    class FakeConnection:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def cursor(self):
            return FakeCursor()

    monkeypatch.setattr(
        csv_loader.psycopg,
        "connect",
        lambda *args, **kwargs: FakeConnection(),
    )

    csv_file = tmp_path / "orders.csv"

    row = {
        "order_id": " ord001 ",
        "customer_email": "test@example.com",
        "phone": "1234567890",
        "amount": "25.50",
        "order_date": "2026-12-10",
        "status": "paid",
    }

    create_csv(csv_file, [row])

    first = load_orders(
        csv_path=csv_file,
        database_url="fake",
    )

    row["order_id"] = "ORD001"
    create_csv(csv_file, [row])

    second = load_orders(
        csv_path=csv_file,
        database_url="fake",
    )

    assert first["inserted_rows"] == 1
    assert first["duplicate_rows"] == 0
    assert second["inserted_rows"] == 0
    assert second["duplicate_rows"] == 1

def test_loader_accepts_when_reject_share_is_within_threshold(
    tmp_path, monkeypatch
):
    csv_file = tmp_path / "orders.csv"

    create_csv(csv_file, [
        {
            "order_id": "",
            "customer_email": "",
            "phone": "",
            "amount": "",
            "order_date": "",
            "status": "",
        },
        {
            "order_id": "ORD002",
            "customer_email": "test@example.com",
            "phone": "1234567890",
            "amount": "25.50",
            "order_date": "2026-12-10",
            "status": "paid",
        },
    ])

    class FakeCursor:
        rowcount = 0

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def execute(self, query, params=None):
            if "INSERT INTO orders" in query:
                self.rowcount = 1

    class FakeConnection:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def cursor(self):
            return FakeCursor()

    monkeypatch.setattr(
        csv_loader.psycopg,
        "connect",
        lambda *args, **kwargs: FakeConnection(),
    )

    monkeypatch.setattr(
        csv_loader,
        "REJECT_PATH",
        tmp_path / "rejected.jsonl",
    )
    monkeypatch.setattr(
        csv_loader,
        "REPORT_PATH",
        tmp_path / "report.json",
    )

    result = load_orders(
        csv_path=csv_file,
        database_url="fake",
        max_reject_share=0.50,
    )

    assert result["status"] == "accepted"
    assert result["rejected_rows"] == 1
    assert result["inserted_rows"] == 1

def test_report_contains_data_quality_metrics(tmp_path, monkeypatch):
    csv_file = tmp_path / "orders.csv"
    report_file = tmp_path / "report.json"

    create_csv(csv_file, [
        {
            "order_id": "ORD003",
            "customer_email": "test@example.com",
            "phone": "1234567890",
            "amount": "25.50",
            "order_date": "2026-12-10",
            "status": "paid",
        },
        {
            "order_id": "ORD003",
            "customer_email": "test@example.com",
            "phone": "1234567890",
            "amount": "25.50",
            "order_date": "2026-12-10",
            "status": "paid",
        },
    ])

    class FakeCursor:
        rowcount = 0

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def execute(self, query, params=None):
            if "INSERT INTO orders" in query:
                self.rowcount = 1

    class FakeConnection:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def cursor(self):
            return FakeCursor()

    monkeypatch.setattr(
        csv_loader.psycopg,
        "connect",
        lambda *args, **kwargs: FakeConnection(),
    )
    monkeypatch.setattr(
        csv_loader,
        "REJECT_PATH",
        tmp_path / "rejected.jsonl",
    )
    monkeypatch.setattr(
        csv_loader,
        "REPORT_PATH",
        report_file,
    )

    result = load_orders(
        csv_path=csv_file,
        database_url="fake",
    )

    assert "empty_value_shares" in result
    assert "csv_duplicate_rows" in result
    assert "duplicate_rate" in result
    assert "orders_per_day" in result

    assert result["csv_duplicate_rows"] == 1
    assert result["duplicate_rate"] == 0.5
    assert result["orders_per_day"] == {"2026-12-10": 2}
    assert report_file.exists()