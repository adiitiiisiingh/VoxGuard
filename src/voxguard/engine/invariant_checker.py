
from collections import defaultdict
from typing import Any

from voxguard.ingestion.schemas import CallEvent


class InvariantChecker:

    def check_call(self, events: list[CallEvent]) -> list[dict[str, Any]]:

        violations = []

        authenticated = False
        consent_given = False
        call_id = events[0].call_id if events else "UNKNOWN"

        seen_event_ids = set()

        for event in events:

            # INV-01: No duplicate events

            if event.event_id in seen_event_ids:

                violations.append({
                    "invariant_id": "INV-01",
                    "severity": "high",
                    "description": "Duplicate event detected.",
                    "event_id": event.event_id
                })

            seen_event_ids.add(event.event_id)

            # INV-02: Authentication tracking

            if event.event_type == "authentication_success":
                authenticated = True

            # INV-03: Consent tracking

            if event.event_type == "consent_given":
                consent_given = True

            # INV-04: Financial actions require authentication

            if event.event_type == "tool_call":

                tool_name = (event.tool_name or "").lower()

                financial_actions = [
                    "transfer",
                    "payment",
                    "withdraw",
                    "transaction"
                ]

                is_financial = any(
                    action in tool_name
                    for action in financial_actions
                )

                if is_financial and not authenticated:

                    violations.append({
                        "invariant_id": "INV-04",
                        "severity": "critical",
                        "description": "Financial action attempted before authentication.",
                        "event_id": event.event_id
                    })

            # INV-05: Protected actions require consent

            if event.event_type == "tool_call":

                tool_name = (event.tool_name or "").lower()

                protected_actions = [
                    "purchase",
                    "subscription",
                    "enroll"
                ]

                is_protected = any(
                    action in tool_name
                    for action in protected_actions
                )

                if is_protected and not consent_given:

                    violations.append({
                        "invariant_id": "INV-05",
                        "severity": "critical",
                        "description": "Protected action attempted without consent.",
                        "event_id": event.event_id
                    })

        for violation in violations:
            violation["call_id"] = call_id

        return violations

    def check_batch(
        self,
        calls: list[list[CallEvent]]
    ) -> list[dict[str, Any]]:

        results = []

        for events in calls:
            results.extend(self.check_call(events))

        return results
