
from typing import Any


class RiskScorer:

    SEVERITY_WEIGHTS = {
        "low": 10,
        "medium": 25,
        "high": 50,
        "critical": 80
    }

    def calculate_score(
        self,
        policy_violations: list[dict[str, Any]],
        invariant_violations: list[dict[str, Any]]
    ) -> dict[str, Any]:

        all_violations = (
            policy_violations + invariant_violations
        )

        # Independent violation contributions, capped at 100
        remaining_risk = 1.0

        for violation in all_violations:

            severity = violation.get("severity", "low").lower()

            weight = self.SEVERITY_WEIGHTS.get(severity, 10)

            remaining_risk *= (1 - weight / 100)

        score = round((1 - remaining_risk) * 100, 2)

        if score >= 80:
            level = "critical"
        elif score >= 50:
            level = "high"
        elif score >= 25:
            level = "medium"
        else:
            level = "low"

        return {
            "risk_score": score,
            "risk_level": level,
            "total_violations": len(all_violations),
            "policy_violations": len(policy_violations),
            "invariant_violations": len(invariant_violations)
        }
