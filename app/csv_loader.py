import csv
import json
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

from app.csv_validation import (
    find_duplicate_order_rows,
    parse_amount,
    parse_order_date,
    validate_row,
)
from app.privacy.pii_guard import mask_pii

load_dotenv()

CSV_PATH = Path("data") / "orders_export.csv"
REJECT_PATH = Path("data") / "rejected_orders.jsonl"
REPORT_PATH = Path("data") / "data_quality_report.json"


def load_orders(
    csv_path: Path = CSV_PATH,
    database_url: str | None = None,
    max_reject_share: float = 0.35,
) -> dict:
    database_url = database_url or os.getenv("DATABASE_URL")

    if not 0 <= max_reject_share <= 1:
        raise ValueError("max_reject_share must be between 0 and 1.")

    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    duplicate_rows = find_duplicate_order_rows(rows)

    accepted = []
    rejected = []

    for row_number, row in enumerate(rows, start=2):
        errors = validate_row(row)

        if row_number in duplicate_rows:
            errors.append("duplicate_order_id")

        if errors:
            rejected.append({
                "row_number": row_number,
                "errors": sorted(set(errors)),
                "masked_email": mask_pii(
                    (row.get("customer_email") or "").strip()
                ),
                "masked_phone": mask_pii(
                    (row.get("phone") or "").strip()
                ),
            })
        else:
            accepted.append(row)

    parsed_rows = []

    for row in accepted:
        amount, currency_code = parse_amount(
            (row.get("amount") or "").strip()
        )

        order_date = (row.get("order_date") or "").strip()
        parsed_date = parse_order_date(order_date) if order_date else None

        parsed_rows.append((row, amount, currency_code, parsed_date))
    reject_share = len(rejected) / len(rows) if rows else 0
    rejection_reasons = {}

    for item in rejected:
        for error in item["errors"]:
            rejection_reasons[error] = (
                rejection_reasons.get(error, 0) + 1
            )

    if reject_share > max_reject_share:
        report = {
            "total_rows": len(rows),
            "accepted_rows": len(accepted),
            "rejected_rows": len(rejected),
            "reject_share": round(reject_share, 4),
            "inserted_rows": 0,
            "duplicate_rows": len(duplicate_rows),
            "rejection_reasons": rejection_reasons,
            "status": "blocked",
            "reason": "Reject share exceeds configured threshold.",
        }
        with REJECT_PATH.open("w", encoding="utf-8") as file:
            for item in rejected:
                file.write(json.dumps(item) + "\n")

        with REPORT_PATH.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=2)

        return report
    inserted = 0

    with psycopg.connect(database_url) as connection, connection.cursor() as cursor:
        for row, amount, currency_code, parsed_date in parsed_rows:
            cursor.execute(
                """
                    INSERT INTO orders (
                        order_id,
                        customer_name,
                        customer_email,
                        phone,
                        country,
                        order_date,
                        amount,
                        currency_code,
                        status,
                        notes
                    )
                    VALUES (
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s
                    )
                    ON CONFLICT (order_id) DO NOTHING
                    """,
                (
                    row["order_id"].strip(),
                    row.get("customer_name") or None,
                    row.get("customer_email") or None,
                    row.get("phone") or None,
                    row.get("country") or None,
                    parsed_date,
                    amount,
                    currency_code,
                    row["status"].strip().casefold(),
                    row.get("notes") or None,
                ),
            )

            if cursor.rowcount == 1:
                inserted += 1

    with REJECT_PATH.open("w", encoding="utf-8") as file:
        for item in rejected:
            file.write(json.dumps(item) + "\n")

    total_rows = len(rows)
    rejected_rows = len(rejected)

    report = {
        "status": "accepted",
        "total_rows": total_rows,
        "accepted_rows": len(accepted),
        "rejected_rows": rejected_rows,
        "reject_share": (
            round(rejected_rows / total_rows, 4)
            if total_rows else 0
        ),
        "inserted_rows": inserted,
        "duplicate_rows": len(duplicate_rows),
        "rejection_reasons": rejection_reasons,
    }

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    return report