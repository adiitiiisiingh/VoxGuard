
import json

from voxguard.audit.logger import AuditLogger


def test_audit_log_creation(tmp_path):

    logger = AuditLogger(
        tmp_path / "test.db"
    )

    risk = {
        "risk_score": 80,
        "risk_level": "critical",
        "total_violations": 1
    }

    violations = [
        {
            "policy_id": "POL-001",
            "severity": "critical"
        }
    ]

    logger.log_result(
        "CALL001",
        risk,
        violations
    )

    logs = logger.get_all_logs()

    assert len(logs) == 1
    assert logs[0]["call_id"] == "CALL001"
    assert logs[0]["risk_level"] == "critical"


def test_call_specific_logs(tmp_path):

    logger = AuditLogger(
        tmp_path / "test.db"
    )

    risk = {
        "risk_score": 0,
        "risk_level": "low",
        "total_violations": 0
    }

    logger.log_result("CALL001", risk, [])
    logger.log_result("CALL002", risk, [])

    logs = logger.get_call_logs("CALL001")

    assert len(logs) == 1
    assert logs[0]["call_id"] == "CALL001"


def test_violation_json_persistence(tmp_path):

    logger = AuditLogger(
        tmp_path / "test.db"
    )

    risk = {
        "risk_score": 80,
        "risk_level": "critical",
        "total_violations": 1
    }

    violations = [
        {"policy_id": "POL-001"}
    ]

    logger.log_result(
        "CALL001",
        risk,
        violations
    )

    logs = logger.get_all_logs()

    stored = json.loads(
        logs[0]["audit_result"]
    )

    assert stored[0]["policy_id"] == "POL-001"
