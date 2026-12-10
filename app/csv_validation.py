import re
from datetime import date, datetime
from decimal import Decimal

ALLOWED_STATUSES = {
    "pending",
    "paid",
    "shipped",
    "delivered",
    "cancelled",
    "refunded",
    "processing",
    "on hold",
    "returned",
    "complete",
}


def normalize_order_id(value: str) -> str:
    return value.strip().casefold()


def validate_row(row: dict) -> list[str]:
    errors = []

    order_id = normalize_order_id(row.get("order_id") or "")

    if not order_id:
        errors.append("missing_order_id")

    email = (row.get("customer_email") or "").strip()
    if email and not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email,
    ):
        errors.append("invalid_email")

    phone = (row.get("phone") or "").strip()
    if phone and not re.fullmatch(r"\+?[\d\s().-]{7,20}", phone):
        errors.append("invalid_phone")

    amount = (row.get("amount") or "").strip()
    if amount:
        try:
            parse_amount(amount)
        except ValueError:
            errors.append("invalid_amount")

    order_date = (row.get("order_date") or "").strip()
    if order_date:
        try:
            parse_order_date(order_date)
        except ValueError:
            errors.append("invalid_order_date")

    status = (row.get("status") or "").strip().casefold()
    if status not in ALLOWED_STATUSES:
        errors.append("invalid_status")

    return errors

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
        return None, None

    currency_symbols = {
        "$": "USD",
        "£": "GBP",
        "€": "EUR",
        "₹": "INR",
    }

    currency_code = None

    for symbol, code in currency_symbols.items():
        if value.startswith(symbol):
            currency_code = code
            value = value[len(symbol):].strip()
            break

    # Accept plain numbers or correctly grouped thousands.
    number_pattern = r"(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d{1,2})?"

    if not re.fullmatch(number_pattern, value):
        raise ValueError("Invalid amount format.")

    amount = Decimal(value.replace(",", ""))

    if not amount.is_finite() or amount < 0:
        raise ValueError("Amount must be non-negative.")

    return amount, currency_code

def parse_order_date(value: str) -> date:
    value = (value or "").strip()

    if not value:
        raise ValueError("Date is missing.")

    # ISO format: YYYY-MM-DD
    try:
        return date.fromisoformat(value)
    except ValueError:
        pass

    # Day-first format: DD/MM/YYYY
    try:
        parts = value.split("/")
        if len(parts) == 3 and len(parts[2]) == 4:
            first = int(parts[0])
            second = int(parts[1])

            if first > 12 and second <= 12:
                return datetime.strptime(value, "%d/%m/%Y").date()

            if second > 12 and first <= 12:
                return datetime.strptime(value, "%m/%d/%Y").date()
    except ValueError:
        pass

    # Dates such as 10 Sep 2026
    try:
        return datetime.strptime(value, "%d %b %Y").date()
    except ValueError:
        pass

    raise ValueError("Invalid or ambiguous date format.")