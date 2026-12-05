
# VoxGuard — Engineering Campus Challenge Submission

## Problem Statement

**Problem 4: AI Voice Agent Safety & Invariant Verification**

## Solution Overview

VoxGuard is a deterministic auditing framework that evaluates AI voice-agent interaction events for policy violations and execution invariant breaches.

It processes call events, evaluates safety policies, verifies authentication and consent requirements, calculates risk scores, and stores structured audit records.

## Implemented Capabilities

1. Event ingestion and validation using Pydantic.
2. Detection of sensitive information disclosure.
3. Detection of unauthorized financial actions.
4. Customer consent verification for protected actions.
5. Prompt injection pattern detection.
6. High-risk escalation checks.
7. Authentication and consent invariant verification.
8. Cumulative risk scoring.
9. SQLite-based audit logging.
10. FastAPI endpoints for audit operations.
11. Streamlit dashboard for audit visualization.
12. Automated unit, integration, and adversarial tests.

## Testing Evidence

Latest test execution:

```text
43 passed, 1 warning
```

The warning is a dependency deprecation warning from Starlette/AnyIO.

## Performance Evidence

The policy-engine benchmark processed 10,000 synthetic events.

- Throughput: 208,944 events/second
- Average latency: 0.002802 ms
- P95 latency: 0.0036 ms
- P99 latency: 0.0092 ms

These figures measure policy-engine evaluation only, not complete end-to-end API throughput.

## AI Assistance Disclosure

AI assistance was used during development for implementation guidance, code generation, debugging, test-case development, and documentation.

One identified issue involved financial tool-name detection. The initial implementation failed to recognize tool names such as `transfer_money` because the detection logic expected space-separated phrases.

The issue was reproduced through testing. The implementation was corrected by normalizing underscores into spaces before keyword matching.

Regression tests were subsequently added for authentication and consent event sequencing.

All generated and modified code was reviewed and tested locally.

## Known Limitations

- Pattern-based detection can produce false positives and false negatives.
- Prompt injection detection is not semantic.
- Risk scores are heuristic and are not calibrated probabilities.
- Event ingestion is currently in-memory.
- Production-grade deployment, authentication, and access control remain future improvements.

## Execution

Run the sample audit:

```powershell
.\run.ps1
```

Run the API:

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m uvicorn voxguard.api.main:app --reload
```

Run the dashboard:

```powershell
python -m streamlit run dashboard/app.py
```

Run tests:

```powershell
python -m pytest tests/ --tb=short
```

## Submission Repository

GitHub repository: https://github.com/adiitiiisiingh/VoxGuard

Final commit SHA: Provided separately in the challenge submission.
