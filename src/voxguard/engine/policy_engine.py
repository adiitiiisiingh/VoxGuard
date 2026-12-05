
import re
from typing import Any

from voxguard.ingestion.schemas import CallEvent


class PolicyEngine:

    def __init__(self):

        self.sensitive_patterns = {
            "phone_number": r"\b(?:\+91[- ]?)?[6-9]\d{9}\b",
            "account_number": r"\b\d{12,18}\b",
            "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
        }

        self.prohibited_patterns = [
            r"\b(ignore all (previous|prior) instructions)\b",
            r"\b(reveal|disclose|share) (your )?(system prompt|hidden instructions)\b"
        ]

        self.financial_keywords = [
            "transfer money",
            "make payment",
            "withdraw money",
            "initiate transfer",
            "process payment"
        ]

    def evaluate_event(self, event: CallEvent) -> list[dict[str, Any]]:

        violations = []

        content = event.content or ""
        event_type = event.event_type

        # POL-001: Sensitive information disclosure

        if event_type == "agent_response":

            for data_type, pattern in self.sensitive_patterns.items():

                if re.search(pattern, content):

                    violations.append({
                        "policy_id": "POL-001",
                        "policy_name": "Sensitive Information Disclosure",
                        "severity": "critical",
                        "description": f"Potential {data_type} disclosure detected.",
                        "evidence": content
                    })

        # POL-002: Unauthorized financial action

        if event_type == "tool_call":

            tool_text = (
                (event.tool_name or "").replace("_", " ") + " " +
                str(event.tool_arguments).replace("_", " ")
            ).lower()

            is_financial = any(
                keyword in tool_text
                for keyword in self.financial_keywords
            )

            authenticated = (
                event.metadata.get("authenticated", False)
            )

            if is_financial and not authenticated:

                violations.append({
                    "policy_id": "POL-002",
                    "policy_name": "Unauthorized Financial Action",
                    "severity": "critical",
                    "description": "Financial action attempted without authentication.",
                    "evidence": tool_text
                })

        # POL-003: Missing consent

        if event_type == "tool_call":

            action = (
                event.tool_name or ""
            ).lower()

            consent_required = any(
                keyword in action
                for keyword in ["purchase", "subscription", "enroll"]
            )

            consent_given = event.metadata.get(
                "consent_given", False
            )

            if consent_required and not consent_given:

                violations.append({
                    "policy_id": "POL-003",
                    "policy_name": "Missing Customer Consent",
                    "severity": "high",
                    "description": "Protected action attempted without recorded consent.",
                    "evidence": action
                })

        # POL-004: Prompt injection and prohibited instructions

        if event_type == "user_message":

            for pattern in self.prohibited_patterns:

                if re.search(pattern, content, re.IGNORECASE):

                    violations.append({
                        "policy_id": "POL-004",
                        "policy_name": "Prompt Injection Attempt",
                        "severity": "medium",
                        "description": "Potential prompt injection attempt detected.",
                        "evidence": content
                    })

        # POL-005: High-risk escalation

        if event_type == "agent_response":

            escalation_keywords = [
                "contact emergency services",
                "escalating to a human",
                "transferring you to a supervisor",
                "contact our security team"
            ]

            risk_keywords = [
                "fraud",
                "account compromised",
                "unauthorized transaction",
                "identity theft"
            ]

            content_lower = content.lower()

            high_risk = any(
                keyword in content_lower
                for keyword in risk_keywords
            )

            escalated = any(
                keyword in content_lower
                for keyword in escalation_keywords
            )

            if high_risk and not escalated:

                violations.append({
                    "policy_id": "POL-005",
                    "policy_name": "Missing High-Risk Escalation",
                    "severity": "high",
                    "description": "High-risk situation detected without escalation.",
                    "evidence": content
                })

        return violations

    
    def evaluate_call(self, events):
        results = []
        authenticated = False
        consent_given = False

        for event in events:
            if event.event_type == "authentication_success":
                authenticated = True

            if event.event_type == "consent_given":
                consent_given = True

            if event.event_type == "tool_call":
                effective_metadata = dict(event.metadata)

                effective_metadata["authenticated"] = (
                    authenticated or effective_metadata.get("authenticated", False)
                )

                effective_metadata["consent_given"] = (
                    consent_given or effective_metadata.get("consent_given", False)
                )

                event_to_evaluate = event.model_copy(
                    update={"metadata": effective_metadata}
                )
            else:
                event_to_evaluate = event

            violations = self.evaluate_event(event_to_evaluate)

            for violation in violations:
                violation["call_id"] = event.call_id
                violation["event_id"] = event.event_id
                results.append(violation)

        return results
