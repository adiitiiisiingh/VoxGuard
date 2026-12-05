
# VoxGuard
### AI Voice Agent Safety & Invariant Verification

VoxGuard is a deterministic safety auditing system designed to monitor AI voice-agent interactions, detect policy violations, verify execution invariants, calculate risk scores, and maintain auditable records.

## Key Features

- **Event Ingestion:** Validates and processes voice-agent interaction events.
- **Policy Engine:** Detects sensitive information disclosure, unauthorized financial actions, missing consent, prompt injection attempts, and missing high-risk escalation.
- **Invariant Verification:** Checks authentication, consent, and event integrity requirements.
- **Risk Scoring:** Calculates cumulative risk scores based on violation severity.
- **Audit Logging:** Persists audit results in SQLite.
- **REST API:** Provides endpoints for auditing calls and retrieving audit records.
- **Dashboard:** Visualizes audit statistics, risk distribution, and individual audit trails.
- **Adversarial Testing:** Tests malicious, unauthorized, and edge-case scenarios.
- **Performance Benchmarking:** Measures policy-engine evaluation throughput and latency.

## Architecture

```text
Voice Agent Events
       |
       v
Event Ingestion
       |
       v
Policy Engine ---- Invariant Checker
       |                  |
       +--------+---------+
                |
                v
           Risk Scorer
                |
                v
          Audit Pipeline
                |
          +-----+------+
          |            |
          v            v
       SQLite       REST API
                       |
                       v
                   Dashboard
```

## Technology Stack

- Python 3.12
- FastAPI
- Pydantic
- SQLite
- Streamlit
- Pytest

## Project Structure

```text
voxguard/
├── src/voxguard/
│   ├── ingestion/
│   ├── engine/
│   ├── audit/
│   ├── api/
│   └── run.py
├── tests/
├── data/
├── dashboard/
├── benchmarks/
├── requirements.txt
├── requirements-lock.txt
├── Dockerfile
├── run.ps1
├── README.md
└── SUBMISSION.md
```

## Setup

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install pinned dependencies:

```powershell
pip install -r requirements-lock.txt
```

## Run the Sample Audit

From the project root:

```powershell
.\run.ps1
```

The sample dataset contains two calls:
- CALL001: No detected violations.
- CALL002: Sensitive account-number disclosure detected.

## Run the API

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m uvicorn voxguard.api.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

## Run the Dashboard

```powershell
python -m streamlit run dashboard/app.py
```

## Run Tests

```powershell
python -m pytest tests/ --tb=short
```

## Run Performance Benchmark

```powershell
python benchmarks/run_benchmark.py
```

## Benchmark Results

The policy-engine benchmark processed 10,000 synthetic events.

| Metric | Result |
|---|---:|
| Events processed | 10,000 |
| Throughput | 208,944 events/sec |
| Average latency | 0.002802 ms |
| P95 latency | 0.0036 ms |
| P99 latency | 0.0092 ms |

These measurements represent policy-engine evaluation, not full API or database throughput. Results depend on the execution environment.

## Limitations

- Detection currently relies on deterministic patterns and keyword-based rules.
- Semantic understanding and contextual interpretation are limited.
- Risk scores are heuristic indicators, not calibrated probabilities.
- The prototype uses SQLite and in-memory event ingestion.
- Production deployment would require stronger identity verification, persistent event ingestion, monitoring, and security controls.

## Project Goal

Demonstrate an auditable, testable, and deterministic safety-verification layer for AI voice-agent systems.
