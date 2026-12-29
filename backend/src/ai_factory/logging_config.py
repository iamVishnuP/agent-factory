"""Structured logging and recursive secret redaction utilities."""

from __future__ import annotations

import logging
import re
import traceback
from collections.abc import Iterable, Mapping
from typing import Any

from rich.logging import RichHandler

REDACTED_PLACEHOLDER: str = "[REDACTED]"
SENSITIVE_KEY_NAMES: frozenset[str] = frozenset(
    {
        "api_key",
        "apikey",
        "authorization",
        "x-api-key",
        "x-goog-api-key",
        "token",
        "access_token",
        "refresh_token",
        "secret",
        "client_secret",
        "password",
        "passwd",
        "gemini_api_key",
        "groq_api_key",
        "openrouter_api_key",
    }
)

_SECRET_PATTERNS = (
    re.compile(r"AIza[0-9A-Za-z\-_]{20,}"),
    re.compile(r"gsk_[0-9A-Za-z\-_]{20,}"),
    re.compile(r"sk-or-v1-[0-9A-Za-z\-_]{20,}"),
    re.compile(r"sk-[0-9A-Za-z\-_]{20,}"),
    re.compile(
        r"(?i)(authorization['\"]?\s*[:=]\s*['\"]?bearer\s+)(?!\[REDACTED\])([^\s'\",;}\]\\]+)"
    ),
    re.compile(r"(?i)(\bbearer\s+)([A-Za-z0-9\-._~+/]{12,}=*)"),
    re.compile(
        r"(?i)((?:x-goog-api-key|x-api-key|api[-_]?key|access[-_]?token|client[-_]?secret)"
        r"['\"]?\s*[:=]\s*['\"]?)(?!\[REDACTED\])([^\s'\",;}\]&\\]+)"
    ),
    re.compile(
        r"(?i)([?&](?:key|api_key|apikey|token|access_token|secret)=)(?!\[REDACTED\])([^&\s'\"\)\]}]+)"
    ),
)
_RECORD_STANDARD_ATTRS = frozenset(logging.makeLogRecord({}).__dict__)


def redact_secrets(text: str, extra_secrets: Iterable[str] = ()) -> str:
    """Scrub common vendor credentials, credential fields, and configured values."""
    redacted = text
    for secret in sorted((s for s in extra_secrets if s and len(s) >= 6), key=len, reverse=True):
        redacted = redacted.replace(secret, REDACTED_PLACEHOLDER)
    for pattern in _SECRET_PATTERNS:
        if pattern.groups == 2:
            redacted = pattern.sub(rf"\1{REDACTED_PLACEHOLDER}", redacted)
        else:
            redacted = pattern.sub(REDACTED_PLACEHOLDER, redacted)
    return redacted


def redact_object(
    value: Any,
    extra_secrets: Iterable[str] = (),
    *,
    _depth: int = 0,
    _max_depth: int = 12,
) -> Any:
    """Recursively redact secret-bearing values while preserving container types."""
    if _depth >= _max_depth:
        return REDACTED_PLACEHOLDER
    if isinstance(value, str):
        return redact_secrets(value, extra_secrets)
    if isinstance(value, (bytes, bytearray)):
        return type(value)(
            redact_secrets(value.decode("utf-8", errors="replace"), extra_secrets).encode()
        )
    if hasattr(value, "get_secret_value"):
        return REDACTED_PLACEHOLDER
    if isinstance(value, BaseException):
        return redact_exception(value, extra_secrets)
    if isinstance(value, Mapping):
        result = {}
        for key, item in value.items():
            sensitive = str(key).casefold() in SENSITIVE_KEY_NAMES
            if sensitive:
                result[key] = (
                    type(item)(REDACTED_PLACEHOLDER for _ in item)
                    if isinstance(item, (list, tuple, set, frozenset))
                    else REDACTED_PLACEHOLDER
                )
            else:
                result[key] = redact_object(
                    item, extra_secrets, _depth=_depth + 1, _max_depth=_max_depth
                )
        return result
    if isinstance(value, list):
        return [
            redact_object(item, extra_secrets, _depth=_depth + 1, _max_depth=_max_depth)
            for item in value
        ]
    if isinstance(value, tuple):
        return tuple(
            redact_object(item, extra_secrets, _depth=_depth + 1, _max_depth=_max_depth)
            for item in value
        )
    if isinstance(value, (set, frozenset)):
        items = (
            redact_object(item, extra_secrets, _depth=_depth + 1, _max_depth=_max_depth)
            for item in value
        )
        return type(value)(items)
    return value


def redact_exception(exc: BaseException, extra_secrets: Iterable[str] = ()) -> str:
    """Return a safe summary of the exception itself."""
    return redact_secrets(
        "".join(traceback.format_exception_only(type(exc), exc)).strip(), extra_secrets
    )


class SecretRedactingFilter(logging.Filter):
    """Redact message, structured extras, and traceback text on a log record."""

    def __init__(self, secrets: Iterable[str] = ()) -> None:
        super().__init__()
        self._secrets = tuple(secrets)

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str) and record.args:
            try:
                record.msg = redact_secrets(record.getMessage(), self._secrets)
                record.args = ()
            except TypeError:
                record.msg = redact_secrets(record.msg, self._secrets)
                record.args = redact_object(record.args, self._secrets)
        else:
            record.msg = redact_object(record.msg, self._secrets)
            record.args = redact_object(record.args, self._secrets)
        for name, value in tuple(record.__dict__.items()):
            if name not in _RECORD_STANDARD_ATTRS:
                record.__dict__[name] = redact_object(value, self._secrets)
        if record.exc_info:
            record.exc_text = redact_secrets(
                "".join(traceback.format_exception(*record.exc_info)), self._secrets
            )
            record.exc_info = None
        elif record.exc_text:
            record.exc_text = redact_secrets(record.exc_text, self._secrets)
        return True


def configure_logging(level: str = "INFO", secrets: Iterable[str] = ()) -> None:
    """Configure application logging with a redacting Rich handler."""
    root = logging.getLogger()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    handler = RichHandler(rich_tracebacks=True, show_path=False, markup=False)
    handler.addFilter(SecretRedactingFilter(secrets))
    handler.setFormatter(logging.Formatter("%(name)s | %(message)s"))
    root.handlers.clear()
    root.addHandler(handler)
    for name in ("httpx", "httpcore", "LiteLLM", "LiteLLM Router"):
        logging.getLogger(name).setLevel(logging.WARNING)
