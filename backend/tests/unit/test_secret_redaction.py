import logging

from pydantic import SecretStr

from ai_factory.logging_config import (
    REDACTED_PLACEHOLDER,
    SecretRedactingFilter,
    redact_exception,
    redact_object,
    redact_secrets,
)


def test_vendor_bearer_header_and_query_secrets_are_scrubbed() -> None:
    text = (
        "AIza"
        + "A" * 24
        + " gsk_"
        + "B" * 24
        + " sk-or-v1-"
        + "C" * 24
        + " sk-"
        + "D" * 24
        + " Authorization: Bearer dummyBearerCredential123"
        + " ?key=dummy-key-value&api_key=dummy-api-value"
    )
    result = redact_secrets(text)
    assert "AIza" not in result and "gsk_" not in result and "sk-or-v1-" not in result
    assert "dummyBearerCredential123" not in result
    assert "dummy-key-value" not in result and "dummy-api-value" not in result
    assert result.count(REDACTED_PLACEHOLDER) >= 6


def test_recursive_structures_and_secretstr() -> None:
    value = {
        "api_key": "dummy-key-value",
        "nested": [
            "?token=dummy-token-value",
            {"Authorization": "Bearer dummyBearerCredential123"},
        ],
        "secret_value": SecretStr("dummy-secret-value"),
    }
    safe = redact_object(value)
    assert safe["api_key"] == REDACTED_PLACEHOLDER
    assert "dummy-token-value" not in str(safe)
    assert safe["nested"][1]["Authorization"] == REDACTED_PLACEHOLDER
    assert safe["secret_value"] == REDACTED_PLACEHOLDER


def test_bytes_containers_and_exception_redaction() -> None:
    assert b"dummy" not in redact_object(b"dummy-key-value", ["dummy-key-value"])
    nested = ("x-api-key: dummy-api-value", {"token": "secret"})
    assert "dummy-api-value" not in str(redact_object(nested))
    assert "dummy-key-value" not in redact_exception(
        ValueError("dummy-key-value"), ["dummy-key-value"]
    )


def test_filter_scrubs_args_extra_and_traceback() -> None:
    try:
        raise RuntimeError("provider ?key=dummy-key-value")
    except RuntimeError:
        record = logging.LogRecord(
            "test",
            logging.ERROR,
            __file__,
            1,
            "payload %s",
            ({"token": "dummy-token-value"},),
            None,
        )
        record.private_data = {"api_key": "dummy-api-value"}
        record.exc_info = __import__("sys").exc_info()
    assert SecretRedactingFilter().filter(record)
    assert "dummy-token-value" not in str(record.args)
    assert "dummy-api-value" not in str(record.private_data)
    assert "dummy-key-value" not in (record.exc_text or "")
    assert record.exc_info is None


def test_quoted_json_and_python_dict_credentials_are_redacted() -> None:
    text = """{"api_key": "json-secret-value", "Authorization": "Bearer shorttok"} """
    python_dict = "{'x-goog-api-key': 'python-secret-value'}"
    assert "json-secret-value" not in redact_secrets(text)
    assert "shorttok" not in redact_secrets(text)
    assert "python-secret-value" not in redact_secrets(python_dict)


def test_percent_formatted_messages_and_extras_are_redacted() -> None:
    record = logging.LogRecord(
        "test",
        logging.INFO,
        __file__,
        1,
        "count=%d token=%s",
        (42, "dummy-token-value"),
        None,
    )
    record.private_data = {"api_key": ["dummy-api-value", "another-secret"]}
    assert SecretRedactingFilter(["dummy-token-value"]).filter(record)
    assert record.getMessage() == "count=42 token=[REDACTED]"
    assert record.private_data["api_key"] == [REDACTED_PLACEHOLDER, REDACTED_PLACEHOLDER]


def test_percent_formatted_string_message_redacts_after_interpolation() -> None:
    record = logging.LogRecord(
        "test", logging.INFO, __file__, 1, "%s=%s", ("api_key", "dummy-api-value"), None
    )
    assert SecretRedactingFilter().filter(record)
    assert record.getMessage() == "api_key=[REDACTED]"


def test_redaction_is_idempotent_for_redacted_values() -> None:
    value = "?key=dummy-key-value"
    once = redact_secrets(value)
    assert once == "?key=[REDACTED]"
    assert redact_secrets(once) == once
