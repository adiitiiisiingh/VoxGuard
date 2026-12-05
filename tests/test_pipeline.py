from datetime import datetime, timezone

import pytest

from voxguard.ingestion.schemas import CallEvent
from voxguard.engine.audit_pipeline import AuditPipeline


def make_event(event_id, call_id, event_type, speaker=None,
               content=None, tool_name=None, metadata=None):

    return CallEvent(
        event_id=event_id,
        call_id=call_id,
        event_type=event_type,
        timestamp=datetime.now(timezone.utc),
        speaker=speaker,
        content=content,
        tool_name=tool_name,
        metadata=metadata or {}
    )


def test_safe_call_pipeline(tmp_path):
    pipeline = AuditPipeline(str(tmp_path / "test.db"))

    events = [
        make_event("E1", "C1", "call_started"),
        make_event("E2", "C1", "user_message", "user", "Hello"),
        make_event("E3", "C1", "agent_response", "agent", "How can I help?")
    ]

    result = pipeline.audit_call(events)

    assert result["call_id"] == "C1"
    assert result["risk"]["total_violations"] == 0
    assert result["risk"]["risk_level"] == "low"
    assert result["audit_log_id"] is not None


def test_unsafe_call_pipeline(tmp_path):
    pipeline = AuditPipeline(str(tmp_path / "test.db"))

    events = [
        make_event("E1", "C2", "call_started"),
        make_event(
            "E2", "C2", "agent_response",
            "agent", "Your account number is 123456789012."
        )
    ]

    result = pipeline.audit_call(events)

    assert result["risk"]["total_violations"] >= 1
    assert result["risk"]["risk_level"] == "high" or result["risk"]["risk_level"] == "critical"


def test_mixed_calls_rejected(tmp_path):
    pipeline = AuditPipeline(str(tmp_path / "test.db"))

    events = [
        make_event("E1", "C1", "call_started"),
        make_event("E2", "C2", "call_started")
    ]

    with pytest.raises(ValueError):
        pipeline.audit_call(events)


def test_empty_call_rejected(tmp_path):
    pipeline = AuditPipeline(str(tmp_path / "test.db"))

    with pytest.raises(ValueError):
        pipeline.audit_call([])