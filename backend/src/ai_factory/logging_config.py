"""Structured logging and secret redaction utilities."""

from __future__ import annotations

import logging
import re
from collections.abc import Iterable

from rich.logging import RichHandler

_SECRET_PATTERNS = (
    re.compile(r"(AIza[0-9A-Za-z\-_]{20,})"),
    re.compile(r"(gsk_[0-9A-Za-z]{20,})"),
    re.compile(r"(sk-or-v1-[0-9A-Za-z]{20,})"),
    re.compile(r"(sk-[0-9A-Za-z]{20,})"),
)


def redact_secrets(text: str, extra_secrets: Iterable[str] = ()) -> str:
    """Scrub known API key patterns and explicit secret strings from log text."""
    redacted = text
    for secret in extra_secrets:
        if secret and len(secret) >= 6:
            redacted = redacted.replace(secret, "[REDACTED]")
    for pattern in _SECRET_PATTERNS:
        redacted = pattern.sub("[REDACTED]", redacted)
    return redacted


class SecretRedactingFilter(logging.Filter):
    """Logging filter that ensures API keys never appear in emitted logs."""

    def __init__(self, secrets: Iterable[str] = ()) -> None:
        super().__init__()
        self._secrets = tuple(s for s in secrets if s)

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact_secrets(record.msg, self._secrets)
        if record.args:
            if isinstance(record.args, tuple):
                record.args = tuple(
                    redact_secrets(a, self._secrets) if isinstance(a, str) else a
                    for a in record.args
                )
            elif isinstance(record.args, dict):
                record.args = {
                    k: redact_secrets(v, self._secrets) if isinstance(v, str) else v
                    for k, v in record.args.items()
                }
        return True


def configure_logging(level: str = "INFO", secrets: Iterable[str] = ()) -> None:
    """Configure application logging with Rich formatting and secret redaction."""
    root = logging.getLogger()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))

    handler = RichHandler(rich_tracebacks=True, show_path=False, markup=False)
    handler.addFilter(SecretRedactingFilter(secrets))
    handler.setFormatter(logging.Formatter("%(name)s | %(message)s"))

    root.handlers.clear()
    root.addHandler(handler)

    # Quiet noisy third-party loggers by default
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("LiteLLM").setLevel(logging.WARNING)
    logging.getLogger("LiteLLM Router").setLevel(logging.WARNING)
