
from voxguard.engine.risk_scorer import RiskScorer


def test_no_violations():

    scorer = RiskScorer()

    result = scorer.calculate_score([], [])

    assert result["risk_score"] == 0
    assert result["risk_level"] == "low"


def test_critical_violation():

    scorer = RiskScorer()

    policies = [
        {"severity": "critical"}
    ]

    result = scorer.calculate_score(policies, [])

    assert result["risk_score"] == 80
    assert result["risk_level"] == "critical"


def test_multiple_violations():

    scorer = RiskScorer()

    policies = [
        {"severity": "high"},
        {"severity": "medium"}
    ]

    result = scorer.calculate_score(policies, [])

    assert result["risk_score"] == 62.5
    assert result["risk_level"] == "high"


def test_combined_violations():

    scorer = RiskScorer()

    policies = [
        {"severity": "medium"}
    ]

    invariants = [
        {"severity": "critical"}
    ]

    result = scorer.calculate_score(
        policies,
        invariants
    )

    assert result["total_violations"] == 2
    assert result["policy_violations"] == 1
    assert result["invariant_violations"] == 1


def test_unknown_severity():

    scorer = RiskScorer()

    result = scorer.calculate_score(
        [{"severity": "unknown"}],
        []
    )

    assert result["risk_score"] == 10
