from concurrent.futures import ThreadPoolExecutor

from ai_factory.llm.schemas import ModelAlias, TokenUsage
from ai_factory.llm.usage import UsageRecord, UsageTracker


def _record(index: int, *, success: bool = True) -> UsageRecord:
    return UsageRecord.from_token_usage(
        provider="dummy-provider",
        model="dummy-model",
        requested_alias=ModelAlias.CODER,
        effective_alias=ModelAlias.CODER,
        usage=TokenUsage(
            usage_source="provider",
            prompt_tokens=index,
            completion_tokens=2,
            total_tokens=index + 2,
            estimated_prompt_tokens=3,
            estimated_completion_tokens=2,
            estimated_total_tokens=5,
        ),
        latency_ms=10,
        success=success,
        retry_count=1,
        fallback_used=not success,
    )


def test_tracker_summary_and_fifo_bound() -> None:
    tracker = UsageTracker(max_records=2)
    tracker.record(_record(1))
    tracker.record(_record(2, success=False))
    tracker.record(_record(3))
    assert [row.prompt_tokens for row in tracker.records()] == [2, 3]
    summary = tracker.summary()
    assert summary.total_requests == 2
    assert summary.success_count == 1 and summary.failure_count == 1
    assert summary.fallback_count == 1
    assert summary.by_provider["dummy-provider"].avg_latency_ms == 10
    assert summary.by_alias["coder"] == 2


def test_jsonl_round_trip(tmp_path) -> None:
    path = tmp_path / "nested" / "usage.jsonl"
    tracker = UsageTracker(path)
    tracker.record(_record(7))
    loaded = UsageTracker.load_jsonl(path)
    assert len(loaded) == 1
    assert loaded[0].model == "dummy-model"
    assert loaded[0].prompt_tokens == 7


def test_io_failure_does_not_fail_record(tmp_path) -> None:
    path = tmp_path / "file"
    path.write_text("not a directory", encoding="utf-8")
    tracker = UsageTracker(path / "usage.jsonl")
    tracker.record(_record(1))
    assert len(tracker.records()) == 1


def test_thread_safe_recording() -> None:
    tracker = UsageTracker(max_records=500)
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(lambda n: tracker.record(_record(n)), range(200)))
    assert len(tracker.records()) == 200
    assert tracker.summary().total_requests == 200


def test_clear_records() -> None:
    tracker = UsageTracker()
    tracker.record(_record(1))
    tracker.clear()
    assert tracker.records() == []
