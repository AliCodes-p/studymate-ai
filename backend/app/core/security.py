import hashlib
import hmac
import secrets

_PBKDF2_ALGORITHM = "sha256"
_PBKDF2_ITERATIONS = 600_000
_SALT_BYTES = 16
_SCHEME_PREFIX = "pbkdf2_sha256"


def hash_password(password: str) -> str:
    """Hash a plain-text password using PBKDF2-HMAC-SHA256 with a random salt."""
    salt = secrets.token_bytes(_SALT_BYTES)
    derived_key = hashlib.pbkdf2_hmac(
        _PBKDF2_ALGORITHM,
        password.encode("utf-8"),
        salt,
        _PBKDF2_ITERATIONS,
    )
    return f"{_SCHEME_PREFIX}${_PBKDF2_ITERATIONS}${salt.hex()}${derived_key.hex()}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain-text password against a stored PBKDF2-HMAC-SHA256 hash safely."""
    if not plain_password or not hashed_password:
        return False

    try:
        scheme, iterations_str, salt_hex, expected_hex = hashed_password.split("$", 3)
        if scheme != _SCHEME_PREFIX:
            return False
        iterations = int(iterations_str)
        if iterations <= 0:
            return False
        salt = bytes.fromhex(salt_hex)
        expected_key = bytes.fromhex(expected_hex)
        if not salt or not expected_key:
            return False
        derived_key = hashlib.pbkdf2_hmac(
            _PBKDF2_ALGORITHM,
            plain_password.encode("utf-8"),
            salt,
            iterations,
        )
    except (ValueError, TypeError):
        return False

    return hmac.compare_digest(derived_key, expected_key)
