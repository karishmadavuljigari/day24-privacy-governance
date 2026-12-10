from app.privacy.pii_guard import mask_pii


def protect_input(text: str) -> str:
    """Mask PII before text is sent to a model."""
    return mask_pii(text)


def protect_output(text: str) -> str:
    """Mask PII before model output is returned."""
    return mask_pii(text)