import re
from datetime import date, datetime
from decimal import Decimal

ALLOWED_STATUSES = {
    "pending",
    "paid",
    "shipped",
    "cancelled",
    "refunded",
}

def normalize_order_id(value: str) -> str:
    return value.strip().upper()


def validate_row(row: dict) -> list[str]:
    order_id = normalize_order_id(row.get("order_id") or "")

    # 1. Order ID must be present.
    if not order_id:
        return ["missing_order_id"]

    # 2. Email must be present and valid.
    email = (row.get("customer_email") or "").strip()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return ["invalid_email"]

    # 3. Order date must be a valid supported date.
    order_date = (row.get("order_date") or "").strip()
    try:
        parse_order_date(order_date)
    except ValueError:
        return ["invalid_order_date"]

    # 4. Amount must be a non-negative number.
    amount = (row.get("amount") or "").strip()
    try:
        if not amount:
            raise ValueError("Amount is missing.")
        parse_amount(amount)
    except ValueError:
        return ["invalid_amount"]

    # 5. Status must be one of the allowed values.
    status = (row.get("status") or "").strip().casefold()
    if status not in ALLOWED_STATUSES:
        return ["invalid_status"]

    return []
def find_duplicate_order_rows(rows: list[dict]) -> set[int]:
    seen_ids = set()
    duplicate_rows = set()

    for row_number, row in enumerate(rows, start=2):
        order_id = normalize_order_id(row.get("order_id") or "")

        if not order_id:
            continue

        if order_id in seen_ids:
            duplicate_rows.add(row_number)
        else:
            seen_ids.add(order_id)

    return duplicate_rows

def parse_amount(value: str) -> tuple[Decimal | None, str | None]:
    value = (value or "").strip()

    if not value:
        raise ValueError("Amount is missing.")

    currency_symbols = {
        "$": "USD",
        "£": "GBP",
        "€": "EUR",
    }

    currency_code = None

    for symbol, code in currency_symbols.items():
        if value.startswith(symbol):
            currency_code = code
            value = value[len(symbol):].strip()
            break

    # Remove spaces and thousands separators.
    value = value.replace(" ", "").replace(",", "")

    try:
        amount = Decimal(value)
    except Exception as exc:
        raise ValueError("Invalid amount.") from exc

    if not amount.is_finite() or amount < 0:
        raise ValueError("Amount must be non-negative.")

    return amount, currency_code
def parse_order_date(value: str) -> date:
    value = (value or "").strip()

    if not value:
        raise ValueError("Date is missing.")

    formats = (
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d %b %Y",
    )

    for date_format in formats:
        try:
            return datetime.strptime(value, date_format).date()
        except ValueError:
            continue

    raise ValueError("Invalid date format or date.")