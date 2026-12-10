import pytest

from app.csv_validation import (
    find_duplicate_order_rows,
    normalize_order_id,
    parse_amount,
    parse_order_date,
    validate_row,
)


def valid_row():
    return {
        "order_id": "ORD001",
        "customer_email": "test@example.com",
        "phone": "1234567890",
        "amount": "25.50",
        "order_date": "2026-12-10",
        "status": "paid",
    }


def test_valid_row_has_no_errors():
    assert validate_row(valid_row()) == []


def test_order_id_normalization():
    assert normalize_order_id(" ORD001 ") == "ORD001"


def test_missing_order_id_is_rejected():
    row = valid_row()
    row["order_id"] = " "
    assert "missing_order_id" in validate_row(row)


@pytest.mark.parametrize(
    "email",
    ["invalid-email", "missing@domain"],
)
def test_invalid_email_is_rejected(email):
    row = valid_row()
    row["customer_email"] = email
    assert "invalid_email" in validate_row(row)

def test_phone_format_is_not_a_validation_rule():
    row = valid_row()
    row["phone"] = "phone text"
    assert validate_row(row) == []


def test_invalid_amount_is_rejected():
    row = valid_row()
    row["amount"] = "not-a-number"
    assert "invalid_amount" in validate_row(row)


def test_negative_amount_is_rejected():
    row = valid_row()
    row["amount"] = "-10"
    assert "invalid_amount" in validate_row(row)


def test_invalid_date_is_rejected():
    row = valid_row()
    row["order_date"] = "not-a-date"
    assert "invalid_order_date" in validate_row(row)


def test_unknown_status_is_rejected():
    row = valid_row()
    row["status"] = "paid?"
    assert "invalid_status" in validate_row(row)


def test_status_is_case_insensitive():
    row = valid_row()
    row["status"] = " PAID "
    assert validate_row(row) == []

def test_detects_duplicate_ids_after_normalization():
    rows = [
        {"order_id": "ORD001"},
        {"order_id": " ord001 "},
        {"order_id": "ORD002"},
        {"order_id": "Ord002"},
        {"order_id": ""},
    ]

    assert find_duplicate_order_rows(rows) == {3, 5}

def test_parse_amount_with_currency():
    amount, currency = parse_amount("$1,234.50")
    assert amount == 1234.50
    assert currency == "USD"


def test_parse_amount_without_currency():
    amount, currency = parse_amount("250.75")
    assert amount == 250.75
    assert currency is None


def test_parse_amount_rejects_invalid_value():
    with pytest.raises(ValueError):
        parse_amount("free")


def test_parse_order_date_supports_month_name():
    assert str(parse_order_date("10 Sep 2026")) == "2026-09-10"


def test_parse_order_date_rejects_impossible_date():
    with pytest.raises(ValueError):
        parse_order_date("31/02/2026")

def test_validation_stops_at_first_failure():
    row = valid_row()
    row["order_id"] = ""
    row["customer_email"] = "invalid"
    row["amount"] = "-10"

    assert validate_row(row) == ["missing_order_id"]