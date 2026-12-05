from typing import Any

from voxguard.engine.policy_engine import PolicyEngine
from voxguard.engine.invariant_checker import InvariantChecker
from voxguard.engine.risk_scorer import RiskScorer
from voxguard.audit.logger import AuditLogger
from voxguard.ingestion.schemas import CallEvent


class AuditPipeline:
    def __init__(self, db_path="voxguard.db"):
        self.policy_engine = PolicyEngine()
        self.invariant_checker = InvariantChecker()
        self.risk_scorer = RiskScorer()
        self.audit_logger = AuditLogger(db_path)

    def audit_call(self, events: list[CallEvent]) -> dict[str, Any]:

        if not events:
            raise ValueError("Cannot audit an empty call.")

        call_ids = {event.call_id for event in events}

        if len(call_ids) != 1:
            raise ValueError("Events from multiple calls cannot be audited together.")

        call_id = events[0].call_id

        policy_violations = self.policy_engine.evaluate_call(events)

        invariant_violations = self.invariant_checker.check_call(events)

        risk_data = self.risk_scorer.calculate_score(
            policy_violations,
            invariant_violations
        )

        violations = (
            [{"source": "policy", **v} for v in policy_violations]
            + [{"source": "invariant", **v} for v in invariant_violations]
        )

        audit_log_id = self.audit_logger.log_result(
            call_id,
            risk_data,
            violations
        )

        return {
            "call_id": call_id,
            "risk": risk_data,
            "policy_violations": policy_violations,
            "invariant_violations": invariant_violations,
            "violations": violations,
            "audit_log_id": audit_log_id
        }

    def audit_batch(self, calls: list[list[CallEvent]]) -> dict[str, Any]:

        reports = [self.audit_call(events) for events in calls]

        total_violations = sum(
            report["risk"]["total_violations"] for report in reports
        )

        high_risk_calls = sum(
            report["risk"]["risk_level"] in ["high", "critical"]
            for report in reports
        )

        return {
            "total_calls_audited": len(reports),
            "total_violations": total_violations,
            "high_risk_calls": high_risk_calls,
            "reports": reports
        }