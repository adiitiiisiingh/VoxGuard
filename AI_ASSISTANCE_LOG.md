# AI Assistance Audit Log

## Overview
AI assistance was used during development for implementation guidance, debugging, test-case suggestions, and documentation. Generated suggestions were reviewed and tested locally before being retained.

## Recorded Debugging Example

### Issue
The initial financial-action policy check did not detect a tool call named `transfer_money`.

### Expected Behaviour
A financial tool call should be flagged when authentication has not been completed.

### Root Cause
The policy engine searched for phrases such as `transfer money`, while the tool name used an underscore: `transfer_money`. The string formats did not match.

### Diagnosis and Correction
The tool name and arguments are normalized by replacing underscores with spaces before matching financial-action keywords.

### Regression Verification
Regression tests were added to verify:
- A `transfer_money` tool call without prior authentication is flagged.
- A financial tool call after an `authentication_success` event is allowed by this policy check.
- A protected action after a `consent_given` event is allowed by the consent policy check.

The project test suite subsequently passed: 43 tests passed, with one deprecation warning.

## Human Review
AI-generated suggestions were reviewed against the intended policy behaviour. The implementation was run locally, and the relevant tests were executed before submission.

## Scope and Limitations
This log records a representative debugging example, not an exhaustive transcript of every AI interaction. The project remains a prototype; its pattern-based policies and heuristic risk score have known limitations documented in `README.md` and `SUBMISSION.md`.
