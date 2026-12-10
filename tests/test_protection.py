
from app.privacy.protection import (
    protect_input,
    protect_output,
    run_protected_model,
)


def test_protect_input_masks_email():
    result = protect_input("Email me at alice@example.com")

    assert "alice@example.com" not in result
    assert "[EMAIL_ADDRESS]" in result


def test_protect_output_masks_phone():
    result = protect_output("Call me at 9876543210")

    assert "9876543210" not in result
    assert "[PHONE_NUMBER]" in result


def test_run_protected_model_masks_input_and_output():
    received_inputs = []

    def fake_model(prompt):
        received_inputs.append(prompt)
        return "Contact support at 9876543210"

    result = run_protected_model(
        "My email is alice@example.com",
        fake_model,
    )

    assert "[EMAIL_ADDRESS]" in received_inputs[0]
    assert "alice@example.com" not in received_inputs[0]

    assert "[PHONE_NUMBER]" in result
    assert "9876543210" not in result
