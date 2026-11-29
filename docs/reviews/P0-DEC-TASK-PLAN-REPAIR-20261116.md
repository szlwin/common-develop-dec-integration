# P0 DEC Task Plan Repair — 2026-11-16

## Scope

Repair the static native execution plan for `FEATURE-DESC-C3507DA12485` so the
already entered `testing` phase and the required `completion_verification`
phase have one executable task each. This repair only adds the two missing
task records and their dependency edges; it does not alter task state,
revision history, Review records, Evidence, traceability, or lifecycle events.

## Additions

- `TASK-TESTING-DEC-HANDOFF-001`
  - phase: `testing`
  - owner: `TestAgent`
  - reviewer: `TestEvidenceReviewAgent`
  - dependency: `TASK-CODE-REVIEW-DEC-HANDOFF-001`
- `TASK-COMPLETION-VERIFICATION-DEC-HANDOFF-001`
  - phase: `completion_verification`
  - owner: `CompletionVerificationAgent`
  - reviewer: none
  - dependency: `TASK-TESTING-DEC-HANDOFF-001`

Both records use the current phase iteration (`008`), the existing acceptance
trace, the current DEC handoff boundaries, and the native validation entrypoint.
The testing task publishes `TEST-DEC-CONTENT-R01`; completion verification
consumes that revision.

## Controls

The repair is applied atomically after schema validation, followed by native
`long_task validate`. A version-level work event records the repair. No Git
push, merge, release, deployment, or production-code change is included.

## Follow-up corrections during execution

- The first testing attempt exposed an unavailable duplicate source-fixture
  command; it was recorded as `FAILED → REWORK`, and the task plan was repaired
  to retain the canonical root test suite plus native validation.
- A completion-verification command path typo was corrected atomically. The
  premature repair record was explicitly corrected by a subsequent
  `correction_of` work event.
- The passing testing revision is `TEST-DEC-CONTENT-R01` with `REV-000041` and
  Evidence `EVD-000107`–`EVD-000111`; completion verification is
  `COMPLETION-DEC-CONTENT-R01` with Evidence `EVD-000112`.
