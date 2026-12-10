from app.privacy.protection import protect_input, protect_output


def test_protect_input_masks_email():
    result = protect_input("Email me at alice@example.com")

    assert "alice@example.com" not in result
    assert "[EMAIL_ADDRESS]" in result


def test_protect_output_masks_phone():
    result = protect_output("Call me at 9876543210")

    assert "9876543210" not in result
    assert "[PHONE_NUMBER]" in result