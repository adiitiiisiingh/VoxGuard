
import argparse
import json
from collections import defaultdict
from pathlib import Path

from voxguard.ingestion.schemas import CallEvent
from voxguard.engine.audit_pipeline import AuditPipeline


def load_calls(input_path):
    with open(input_path, "r", encoding="utf-8") as file:
        raw_events = json.load(file)

    grouped_events = defaultdict(list)

    for item in raw_events:
        event = CallEvent.model_validate(item)
        grouped_events[event.call_id].append(event)

    return list(grouped_events.values())


def main():
    parser = argparse.ArgumentParser(
        description="VoxGuard AI Voice Agent Safety Auditor"
    )

    parser.add_argument(
        "--input",
        default="data/sample_calls.json",
        help="Path to input JSON file"
    )

    parser.add_argument(
        "--db-path",
        default="voxguard.db",
        help="Path to SQLite audit database"
    )

    args = parser.parse_args()

    input_path = Path(args.input)

    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    calls = load_calls(input_path)

    pipeline = AuditPipeline(args.db_path)
    result = pipeline.audit_batch(calls)

    print("\n========== VOXGUARD AUDIT REPORT ==========\n")

    print(f"Total calls audited : {result['total_calls_audited']}")
    print(f"Total violations    : {result['total_violations']}")
    print(f"High-risk calls     : {result['high_risk_calls']}")

    print("\n--------------- CALL DETAILS ---------------")

    for report in result["reports"]:
        risk = report["risk"]

        print(f"\nCall ID    : {report['call_id']}")
        print(f"Risk Score : {risk['risk_score']}")
        print(f"Risk Level : {risk['risk_level'].upper()}")
        print(f"Violations : {risk['total_violations']}")

        for violation in report["violations"]:
            print(
                f"  - [{violation.get('severity', 'unknown').upper()}] "
                f"{violation.get('policy_name') or violation.get('invariant_id')}: "
                f"{violation['description']}"
            )

    print("\nAudit records saved to:", args.db_path)
    print("\n============================================\n")


if __name__ == "__main__":
    main()
