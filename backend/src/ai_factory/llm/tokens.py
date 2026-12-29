"""Deterministic, offline token estimation for chat prompts and completions."""

from __future__ import annotations

import math
import re
from collections.abc import Mapping, Sequence
from typing import Any

from ai_factory.llm.schemas import ChatMessage, TokenUsage

MESSAGE_OVERHEAD_TOKENS: int = 4
CONVERSATION_OVERHEAD_TOKENS: int = 3
_ALPHA_RE = re.compile(r"[A-Za-z]+")
_DIGIT_RE = re.compile(r"[0-9]+")
_CAMEL_RE = re.compile(r"[A-Z]?[a-z]+|[A-Z]+(?=[A-Z][a-z]|$)|[A-Z]|[0-9]+")
_OPERATORS = (
    "...",
    "==",
    "!=",
    "<=",
    ">=",
    "->",
    "=>",
    "::",
    "//",
    "**",
    "&&",
    "||",
    "+=",
    "-=",
    "*=",
    "/=",
    '"""',
    "'''",
    "```",
)
_PUNCTUATION = frozenset("{}[]().,;:+-*/=<>!&|^~?@#$%\"'\\`")


def _is_cjk(codepoint: int) -> bool:
    return (
        0x2E80 <= codepoint <= 0x9FFF
        or 0xAC00 <= codepoint <= 0xD7AF
        or 0xF900 <= codepoint <= 0xFAFF
        or 0xFF00 <= codepoint <= 0xFFEF
    )


def estimate_text_tokens(text: str) -> int:
    """Estimate tokens using content-sensitive ASCII and Unicode heuristics."""
    if not text:
        return 0
    total = 0.0
    index = 0
    while index < len(text):
        char = text[index]
        cp = ord(char)
        if char == "\n":
            total += 0.5
            index += 1
        elif char == "\t":
            total += 1.0
            index += 1
        elif char == " ":
            end = index + 1
            while end < len(text) and text[end] == " ":
                end += 1
            count = end - index
            if count >= 2:
                total += math.ceil(count / 4.0)
            index = end
        elif cp > 0xFFFF or 0x2600 <= cp <= 0x27BF or 0xFE00 <= cp <= 0xFE0F or cp == 0x200D:
            total += 2.5
            index += 1
        elif _is_cjk(cp):
            total += 1.5
            index += 1
        elif cp > 127:
            total += {2: 0.85, 3: 1.25, 4: 2.0}.get(len(char.encode("utf-8")), 1.25)
            index += 1
        else:
            operator = next((op for op in _OPERATORS if text.startswith(op, index)), None)
            if operator:
                total += 1.0
                index += len(operator)
            elif char.isalpha() and char.isascii():
                match = _ALPHA_RE.match(text, index)
                assert match is not None
                word = match.group()
                pieces = _CAMEL_RE.findall(word)
                total += sum(
                    1.0 if len(piece) <= 5 else math.ceil(len(piece) / 4.0) for piece in pieces
                )
                index += len(word)
            elif char.isdigit():
                match = _DIGIT_RE.match(text, index)
                assert match is not None
                digits = match.group()
                total += math.ceil(len(digits) / 3.0)
                index += len(digits)
            else:
                total += 0.85 if char in _PUNCTUATION else 0.0
                index += 1
    return max(1, math.ceil(total))


def _message_value(message: ChatMessage | Mapping[str, Any], key: str) -> Any:
    return getattr(message, key) if isinstance(message, ChatMessage) else message.get(key, "")


def estimate_tokens(messages: Sequence[ChatMessage | Mapping[str, Any]]) -> int:
    """Estimate prompt tokens including per-message and conversation framing."""
    if not messages:
        return 0
    total = CONVERSATION_OVERHEAD_TOKENS
    for message in messages:
        total += MESSAGE_OVERHEAD_TOKENS
        total += estimate_text_tokens(str(_message_value(message, "role")))
        total += estimate_text_tokens(str(_message_value(message, "content")))
    return total


def _usage_field(raw_usage: Any, field: str) -> int | None:
    if isinstance(raw_usage, Mapping):
        value = raw_usage.get(field)
    else:
        value = getattr(raw_usage, field, None) if raw_usage is not None else None
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None


def build_token_usage(
    raw_usage: Any,
    prompt_messages: Sequence[ChatMessage | Mapping[str, Any]],
    completion_text: str,
) -> TokenUsage:
    """Construct usage metrics without inventing provider-reported exact values."""
    estimated_prompt = estimate_tokens(prompt_messages)
    estimated_completion = estimate_text_tokens(completion_text)
    prompt = _usage_field(raw_usage, "prompt_tokens")
    completion = _usage_field(raw_usage, "completion_tokens")
    if prompt == 0 and estimated_prompt > 0:
        prompt = None
    if completion == 0 and estimated_completion > 0:
        completion = None
    if prompt is not None and completion is not None:
        source = "provider"
        provider_total = _usage_field(raw_usage, "total_tokens")
        total = (
            provider_total
            if provider_total is not None and (provider_total > 0 or prompt + completion == 0)
            else prompt + completion
        )
    elif prompt is not None or completion is not None:
        source = "mixed"
        total = None
    else:
        source = "estimated"
        total = None
    return TokenUsage(
        usage_source=source,
        prompt_tokens=prompt,
        completion_tokens=completion,
        total_tokens=total,
        estimated_prompt_tokens=estimated_prompt,
        estimated_completion_tokens=estimated_completion,
        estimated_total_tokens=estimated_prompt + estimated_completion,
    )


def merge_token_usage(usages: Sequence[TokenUsage]) -> TokenUsage:
    """Combine attempt metrics, preserving exact counts only for fully exact sides."""
    if not usages:
        return TokenUsage()
    prompt_exact = all(item.prompt_tokens is not None for item in usages)
    completion_exact = all(item.completion_tokens is not None for item in usages)
    prompt = sum(item.prompt_tokens or 0 for item in usages) if prompt_exact else None
    completion = sum(item.completion_tokens or 0 for item in usages) if completion_exact else None
    source = (
        "provider"
        if prompt_exact and completion_exact
        else (
            "mixed"
            if prompt_exact
            or completion_exact
            or any(x.usage_source == "mixed" for x in usages)
            or (
                any(x.usage_source == "provider" for x in usages)
                and any(x.usage_source == "estimated" for x in usages)
            )
            else "estimated"
        )
    )
    return TokenUsage(
        usage_source=source,
        prompt_tokens=prompt,
        completion_tokens=completion,
        total_tokens=(prompt + completion)
        if prompt is not None and completion is not None
        else None,
        estimated_prompt_tokens=sum(x.estimated_prompt_tokens for x in usages),
        estimated_completion_tokens=sum(x.estimated_completion_tokens for x in usages),
        estimated_total_tokens=sum(
            x.estimated_total_tokens
            if x.estimated_total_tokens
            else x.estimated_prompt_tokens + x.estimated_completion_tokens
            for x in usages
        ),
    )
