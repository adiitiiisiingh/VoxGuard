
from datetime import datetime, timezone

from voxguard.ingestion.schemas import CallEvent
from voxguard.ingestion.processor import CallProcessor


def create_event(event_id, call_id="CALL001"):
    return CallEvent(
        event_id=event_id,
        call_id=call_id,
        event_type="agent_response",
        timestamp=datetime.now(timezone.utc),
        speaker="agent",
        content="Test response"
    )


def test_event_ingestion():
    processor = CallProcessor()

    result = processor.ingest_event(create_event("E001"))

    assert result["status"] == "accepted"
    assert len(processor.get_call_events("CALL001")) == 1


def test_duplicate_event_rejection():
    processor = CallProcessor()

    event = create_event("E001")

    processor.ingest_event(event)
    result = processor.ingest_event(event)

    assert result["status"] == "duplicate"
    assert len(processor.get_call_events("CALL001")) == 1


def test_call_isolation():
    processor = CallProcessor()

    processor.ingest_event(create_event("E001", "CALL001"))
    processor.ingest_event(create_event("E002", "CALL002"))

    assert len(processor.get_call_events("CALL001")) == 1
    assert len(processor.get_call_events("CALL002")) == 1


def test_statistics():
    processor = CallProcessor()

    processor.ingest_event(create_event("E001", "CALL001"))
    processor.ingest_event(create_event("E002", "CALL002"))

    stats = processor.get_statistics()

    assert stats["total_calls"] == 2
    assert stats["total_events"] == 2
