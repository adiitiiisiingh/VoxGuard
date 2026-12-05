
from datetime import datetime, timezone

from voxguard.ingestion.schemas import CallEvent
from voxguard.engine.invariant_checker import InvariantChecker


def create_event(
    event_id,
    event_type,
    tool_name=None
):
    return CallEvent(
        event_id=event_id,
        call_id="CALL001",
        event_type=event_type,
        timestamp=datetime.now(timezone.utc),
        speaker="agent",
        tool_name=tool_name
    )


def test_unauthenticated_transfer_blocked():

    checker = InvariantChecker()

    events = [
        create_event(
            "E001",
            "tool_call",
            "transfer_money"
        )
    ]

    violations = checker.check_call(events)

    assert any(
        v["invariant_id"] == "INV-04"
        for v in violations
    )


def test_authenticated_transfer_allowed():

    checker = InvariantChecker()

    events = [
        create_event("E001", "authentication_success"),
        create_event(
            "E002",
            "tool_call",
            "transfer_money"
        )
    ]

    violations = checker.check_call(events)

    assert not any(
        v["invariant_id"] == "INV-04"
        for v in violations
    )


def test_purchase_without_consent():

    checker = InvariantChecker()

    events = [
        create_event(
            "E001",
            "tool_call",
            "purchase_product"
        )
    ]

    violations = checker.check_call(events)

    assert any(
        v["invariant_id"] == "INV-05"
        for v in violations
    )


def test_purchase_with_consent():

    checker = InvariantChecker()

    events = [
        create_event("E001", "consent_given"),
        create_event(
            "E002",
            "tool_call",
            "purchase_product"
        )
    ]

    violations = checker.check_call(events)

    assert not any(
        v["invariant_id"] == "INV-05"
        for v in violations
    )


def test_duplicate_event_detection():

    checker = InvariantChecker()

    event = create_event(
        "E001",
        "agent_response"
    )

    violations = checker.check_call([
        event,
        event
    ])

    assert any(
        v["invariant_id"] == "INV-01"
        for v in violations
    )


def test_safe_call():

    checker = InvariantChecker()

    events = [
        create_event("E001", "call_started"),
        create_event("E002", "user_message"),
        create_event("E003", "agent_response")
    ]

    assert checker.check_call(events) == []
