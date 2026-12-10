from collections.abc import Callable

from app.privacy.pii_guard import mask_pii


def protect_input(text: str) -> str:
    """Mask PII before text is sent to a model."""
    return mask_pii(text)


def protect_output(text: str) -> str:
    """Mask PII before model output is returned."""
    return mask_pii(text)


def run_protected_model(
    user_input: str,
    model_call: Callable[[str], str],
) -> str:
    """Protect input and output around a model call."""
    safe_input = protect_input(user_input)

    model_output = model_call(safe_input)

    if not isinstance(model_output, str):
        raise TypeError("Model output must be a string.")

    return protect_output(model_output)