from ai_factory.llm.schemas import ChatMessage, TokenUsage
from ai_factory.llm.tokens import (
    build_token_usage,
    estimate_text_tokens,
    estimate_tokens,
    merge_token_usage,
)


def test_text_estimator_handles_empty_cjk_and_supplementary_emoji() -> None:
    assert estimate_text_tokens("") == 0
    assert estimate_text_tokens("你好世界") >= 4
    assert estimate_text_tokens("🚀🔥✨🎉") >= 8


def test_dense_code_exceeds_naive_character_ratio() -> None:
    code = '{"a":1,"someLongIdentifier":foo_bar(3)+x!=y;}' * 20
    assert estimate_text_tokens(code) > len(code) / 3.5


def test_message_framing_and_empty_prompt() -> None:
    messages = [ChatMessage(role="user", content="hello")]
    assert estimate_tokens([]) == 0
    assert estimate_tokens(messages) > estimate_text_tokens("hello")


def test_missing_or_zero_provider_counts_are_not_fabricated() -> None:
    messages = [ChatMessage(role="user", content="nonempty")]
    usage = build_token_usage({"prompt_tokens": 0, "completion_tokens": 0}, messages, "answer")
    assert usage.usage_source == "estimated"
    assert usage.prompt_tokens is None
    assert usage.completion_tokens is None
    assert usage.total_tokens is None
    assert usage.estimated_total_tokens > 0


def test_provider_counts_and_partial_counts() -> None:
    messages = [ChatMessage(role="user", content="hello")]
    exact = build_token_usage({"prompt_tokens": 3, "completion_tokens": 2}, messages, "ok")
    assert (exact.usage_source, exact.total_tokens) == ("provider", 5)
    partial = build_token_usage({"prompt_tokens": 3}, messages, "ok")
    assert partial.usage_source == "mixed"
    assert partial.prompt_tokens == 3 and partial.completion_tokens is None


def test_merge_token_usage_keeps_exactness_semantics() -> None:
    merged = merge_token_usage(
        [
            TokenUsage(
                usage_source="provider", prompt_tokens=2, completion_tokens=3, total_tokens=5
            ),
            TokenUsage(estimated_prompt_tokens=4, estimated_completion_tokens=5),
        ]
    )
    assert merged.usage_source == "mixed"
    assert merged.prompt_tokens is None and merged.total_tokens is None
    assert merged.estimated_total_tokens == 9


def test_zero_provider_total_falls_back_to_component_sum() -> None:
    usage = build_token_usage(
        {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 0},
        [],
        "",
    )
    assert usage.total_tokens == 15
