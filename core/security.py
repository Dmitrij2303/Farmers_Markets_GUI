"""Validation and password-handling helpers for authentication."""

from __future__ import annotations

import string
import unicodedata
from dataclasses import dataclass, field
from typing import Sequence

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from email_validator import EmailNotValidError, validate_email
from zxcvbn import zxcvbn


ph = PasswordHasher()

FORBIDDEN_WHITESPACE = {"\r", "\n", "\t", "\v", "\f"}

MIN_LOGIN_LEN = 3
MAX_LOGIN_LEN = 30

MIN_PASSWORD_LEN = 15
MAX_PASSWORD_LEN = 128
MAX_PASSWORD_BYTES_UTF8 = 512

LOGIN_ALLOWED_CHARS = set(string.ascii_letters + string.digits + "_-")
RESERVED_LOGINS = {
    "admin",
    "administrator",
    "root",
    "system",
    "support",
    "help",
    "null",
    "none",
    "api",
    "me",
    "profile",
    "settings",
}


@dataclass(slots=True)
class PasswordValidationResult:
    """Store the outcome of password validation checks."""

    ok: bool = True
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    zxcvbn_score: int | None = None


def normalize_password_storage(password: str) -> str:
    """Normalize a password string before hashing or verification."""
    return unicodedata.normalize("NFC", password)


def has_leading_or_trailing_whitespace(password: str) -> bool:
    """Return whether a password starts or ends with whitespace."""
    return password[:1].isspace() or password[-1:].isspace()


def has_forbidden_invisible(value: str) -> bool:
    """Check whether a value contains control or forbidden invisible characters."""
    for ch in value:
        if ch in FORBIDDEN_WHITESPACE:
            return True

        category = unicodedata.category(ch)
        if category.startswith("C"):
            return True

    return False


def is_valid_email(email: str) -> bool:
    """Validate email syntax without performing deliverability checks."""
    try:
        validate_email(email, check_deliverability=False)
        return True
    except EmailNotValidError:
        return False


def validate_login(login: str) -> str | None:
    """Validate a login and return an error message when it is invalid."""
    login = login.strip()

    if not login:
        return "Логин не должен быть пустым."

    if len(login) < MIN_LOGIN_LEN:
        return f"Логин должен быть не короче {MIN_LOGIN_LEN} символов."

    if len(login) > MAX_LOGIN_LEN:
        return f"Логин должен быть не длиннее {MAX_LOGIN_LEN} символов."

    if not LOGIN_ALLOWED_CHARS.issuperset(login):
        return "Логин может содержать только латинские буквы, цифры, '_' и '-'."

    if login[0] in "_-":
        return "Логин не должен начинаться с '_' или '-'."

    if login[-1] in "_-":
        return "Логин не должен заканчиваться '_' или '-'."

    if "__" in login or "--" in login:
        return "Логин не должен содержать подряд '__' или '--'."

    if login.casefold() in RESERVED_LOGINS:
        return "Этот логин зарезервирован."

    return None


def validate_password(
    password: str | None,
    *,
    user_inputs: Sequence[str] | None = None,
) -> PasswordValidationResult:
    """Validate password strength, length, and unsafe characters."""
    result = PasswordValidationResult()

    if password is None:
        result.ok = False
        result.errors.append("Пароль отсутствует.")
        return result

    if password == "":
        result.ok = False
        result.errors.append("Пароль не должен быть пустым.")
        return result

    password_nfc = normalize_password_storage(password)

    if len(password_nfc) < MIN_PASSWORD_LEN:
        result.ok = False
        result.errors.append(
            f"Пароль должен быть не короче {MIN_PASSWORD_LEN} символов."
        )

    if len(password_nfc) > MAX_PASSWORD_LEN:
        result.ok = False
        result.errors.append(
            f"Пароль должен быть не длиннее {MAX_PASSWORD_LEN} символов."
        )

    if has_forbidden_invisible(password_nfc):
        result.ok = False
        result.errors.append(
            "Пароль содержит недопустимые управляющие или невидимые символы."
        )

    if has_leading_or_trailing_whitespace(password_nfc):
        result.warnings.append("Пароль начинается или заканчивается пробелом.")

    clean_user_inputs = [
        value.strip() for value in (user_inputs or []) if value and value.strip()
    ]

    strength = zxcvbn(password_nfc, user_inputs=clean_user_inputs)
    result.zxcvbn_score = strength["score"]

    if result.zxcvbn_score < 3:
        result.ok = False
        result.errors.append("Пароль слишком слабый. Выберите более сложный пароль.")
    elif result.zxcvbn_score == 3:
        result.warnings.append("Пароль приемлемый, но его можно сделать ещё сильнее.")

    return result


def hash_password(password: str) -> str:
    """Hash a password using Argon2."""
    password_nfc = normalize_password_storage(password)
    return ph.hash(password_nfc)


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against an Argon2 hash."""
    password_nfc = normalize_password_storage(password)

    try:
        return ph.verify(password_hash, password_nfc)
    except (VerifyMismatchError, InvalidHashError):
        return False
