import re

_EMAIL_REGEX = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
)


def clean_required_text(value: str, field_name: str, uppercase: bool = False) -> str:
    """Trim whitespace, reject blank strings, and optionally uppercase codes."""
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be blank")
    return cleaned.upper() if uppercase else cleaned


def clean_optional_text(value: str | None) -> str | None:
    """Trim optional text fields, normalizing empty strings to None."""
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None


def validate_email_format(value: str) -> str:
    """Normalize email to lowercase and check basic address syntax."""
    cleaned = value.strip().lower()
    if not _EMAIL_REGEX.match(cleaned) or ".." in cleaned:
        raise ValueError("Invalid email address format")
    return cleaned


def validate_non_whitespace_password(value: str) -> str:
    """Reject passwords composed exclusively of whitespace characters."""
    if not value.strip():
        raise ValueError("password cannot be blank or whitespace only")
    return value
