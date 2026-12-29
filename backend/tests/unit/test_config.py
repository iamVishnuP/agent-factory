import pytest

from ai_factory.config import LLMMode, Settings, load_settings


def test_openrouter_fallbacks_parse_normalize_and_deduplicate() -> None:
    settings = Settings(
        LLM_OPENROUTER_FREE_MODEL="openrouter/openrouter/free",
        LLM_OPENROUTER_FALLBACK_MODELS="qwen/qwen3-coder:free,openrouter/qwen/qwen3-coder:free",
    )
    assert settings.resolved_openrouter_models() == [
        "openrouter/openrouter/free",
        "openrouter/qwen/qwen3-coder:free",
    ]
    json_settings = Settings(LLM_OPENROUTER_FALLBACK_MODELS='["meta/one:free", "meta/two:free"]')
    assert json_settings.openrouter_fallback_models == ["meta/one:free", "meta/two:free"]


def test_config_defaults_and_safe_summary() -> None:
    settings = load_settings(_env_file=None, LLM_MODE=LLMMode.LOCAL_ONLY, LLM_USAGE_LOG_PATH="  ")
    assert settings.request_timeout_seconds == 90.0
    assert settings.usage_log_path is None
    summary = settings.safe_summary()
    assert "openrouter/openrouter/free" in summary["openrouter_models"]
    assert summary["usage_log_enabled"] is False


@pytest.mark.parametrize("value", [0, 0.01, 300.1, 500])
def test_request_timeout_bounds(value: float) -> None:
    with pytest.raises(ValueError):
        Settings(_env_file=None, LLM_REQUEST_TIMEOUT_SECONDS=value)


def test_usage_log_path_enables_summary_flag() -> None:
    settings = Settings(_env_file=None, LLM_USAGE_LOG_PATH="logs/usage.jsonl")
    assert settings.usage_log_path == "logs/usage.jsonl"
    assert settings.safe_summary()["usage_log_enabled"] is True
