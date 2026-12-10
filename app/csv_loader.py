
import csv
import json
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

from app.csv_validation import (
    normalize_order_id,
    parse_amount,
    parse_order_date,
    validate_row,
)
from app.privacy.pii_guard import mask_pii

load_dotenv()

CSV_PATH = Path("data") / "orders_export.csv"
REJECT_PATH = Path("data") / "rejected_orders.jsonl"
REPORT_PATH = Path("data") / "data_quality_report.json"


def mask_rejected_row(row: dict) -> dict:
    """Return a copy of a rejected row with email and phone masked."""
    masked_row = dict(row)

    for field in ("customer_email", "phone"):
        masked_row[field] = mask_pii(
            (row.get(field) or "").strip()
        )

    return masked_row


def load_orders(
    csv_path: Path = CSV_PATH,
    database_url: str | None = None,
    max_reject_share: float = 0.35,
) -> dict:
    database_url = database_url or os.getenv("DATABASE_URL")

    if not 0 <= max_reject_share <= 1:
        raise ValueError("max_reject_share must be between 0 and 1.")

    with csv_path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        rows = list(csv.DictReader(file))

    accepted = []
    rejected = []

    # Validate rows and keep only the first failure reason.
    for row_number, row in enumerate(rows, start=2):
        errors = validate_row(row)

        if errors:
            rejected.append({
                "file_line_number": row_number,
                "reason": errors[0],
                "row": mask_rejected_row(row),
            })
        else:
            accepted.append(row)

    # Parse values only after validation succeeds.
    parsed_rows = []

    for row in accepted:
        amount, currency_code = parse_amount(
            (row.get("amount") or "").strip()
        )

        parsed_date = parse_order_date(
            (row.get("order_date") or "").strip()
        )

        parsed_rows.append(
            (row, amount, currency_code, parsed_date)
        )

    # Calculate empty-value shares for each CSV column.
    empty_value_shares = {}

    for field in (rows[0].keys() if rows else []):
        empty_count = sum(
            not (row.get(field) or "").strip()
            for row in rows
        )
        empty_value_shares[field] = round(
            empty_count / len(rows), 4
        ) if rows else 0

    # Detect duplicate order IDs within this CSV.
    seen_ids = set()
    csv_duplicate_count = 0

    for row in accepted:
        order_id = normalize_order_id(row["order_id"])

        if order_id in seen_ids:
            csv_duplicate_count += 1
        else:
            seen_ids.add(order_id)

    duplicate_rate = (
        csv_duplicate_count / len(accepted)
        if accepted else 0
    )

    # Count valid orders by date.
    orders_per_day = {}

    for _, _, _, parsed_date in parsed_rows:
        day = parsed_date.isoformat()
        orders_per_day[day] = orders_per_day.get(day, 0) + 1

    total_rows = len(rows)
    rejected_count = len(rejected)

    reject_share = (
        rejected_count / total_rows if total_rows else 0
    )

    rejection_reasons = {}

    for item in rejected:
        reason = item["reason"]
        rejection_reasons[reason] = (
            rejection_reasons.get(reason, 0) + 1
        )

    # Block imports when the rejection percentage is too high.
    if reject_share > max_reject_share:
        report = {
            "status": "blocked",
            "total_rows": total_rows,
            "accepted_rows": len(accepted),
            "rejected_rows": rejected_count,
            "reject_share": round(reject_share, 4),
            "inserted_rows": 0,
            "duplicate_rows": 0,
            "rejection_reasons": rejection_reasons,
            "empty_value_shares": empty_value_shares,
            "csv_duplicate_rows": csv_duplicate_count,
            "duplicate_rate": round(duplicate_rate, 4),
            "orders_per_day": orders_per_day,
            "reason": "Reject share exceeds configured threshold.",
        }

        with REJECT_PATH.open("w", encoding="utf-8") as file:
            for item in rejected:
                file.write(json.dumps(item) + "\n")

        with REPORT_PATH.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=2)

        return report

    inserted = 0
    duplicate_count = 0

    # Insert valid orders and masked rejected rows.
    with (
        psycopg.connect(database_url) as connection,
        connection.cursor() as cursor,
    ):
        # Keep rejected_rows synchronized with this CSV import.
        cursor.execute("DELETE FROM rejected_rows")

        for item in rejected:
            cursor.execute(
                """
                INSERT INTO rejected_rows (
                    file_line_number,
                    reason,
                    row_data
                )
                VALUES (%s, %s, %s::jsonb)
                """,
                (
                    item["file_line_number"],
                    item["reason"],
                    json.dumps(item["row"]),
                ),
            )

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
                    normalize_order_id(row["order_id"]),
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
            else:
                duplicate_count += 1

    # Save rejected-row details to a local JSONL report.
    with REJECT_PATH.open("w", encoding="utf-8") as file:
        for item in rejected:
            file.write(json.dumps(item) + "\n")

    report = {
        "status": "accepted",
        "total_rows": total_rows,
        "accepted_rows": len(accepted),
        "rejected_rows": rejected_count,
        "reject_share": round(reject_share, 4),
        "inserted_rows": inserted,
        "duplicate_rows": duplicate_count,
        "rejection_reasons": rejection_reasons,
        "empty_value_shares": empty_value_shares,
        "csv_duplicate_rows": csv_duplicate_count,
        "duplicate_rate": round(duplicate_rate, 4),
        "orders_per_day": orders_per_day,
    }

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    # Print aggregate counts only; never print personal data.
    print(f"Read: {total_rows}")
    print(f"Loaded: {inserted}")
    print(f"Duplicate: {duplicate_count}")
    print(f"Rejected: {rejected_count}")

    for reason, count in rejection_reasons.items():
        print(f"Rejected - {reason}: {count}")

    return report


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(
        description="Load and validate synthetic orders."
    )
    parser.add_argument(
        "--max-reject-share",
        type=float,
        default=0.35,
    )
    args = parser.parse_args()

    try:
        result = load_orders(
            max_reject_share=args.max_reject_share
        )
    except ValueError as error:
        parser.error(str(error))

    sys.exit(1 if result["status"] == "blocked" else 0)
