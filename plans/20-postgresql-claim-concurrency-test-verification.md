# Plan 20 — PostgreSQL claim-concurrency test verification (VG-1)

## Status

Proposed — not implemented.

## Traceability

VG-1.

## Background & evidence

- VG-1: the assessment's local test run reported "268 passed, 1 skipped in
  234.86s. The skipped test exercises PostgreSQL-specific claim concurrency"
  — verified: [`tests/unit/test_app.py:94`](../tests/unit/test_app.py) skips
  with `"the claim advisory lock is only exercised on PostgreSQL"` when the
  connection vendor is not PostgreSQL (the local run used the SQLite
  fallback).
- The CI workflow does provision PostgreSQL: the `postgres:16` service
  ([`.github/workflows/test.yaml:29–30`](../.github/workflows/test.yaml))
  with `POSTGRESQL_DB_CONNECT_STRING` wired at `:56`. The gap is *evidence*
  that the test executes (not skipped) in that environment — it was never
  checked.

## Decision gates

None.

## Goal & bounded outcome

Verified evidence that the advisory-lock claim-concurrency test **executes**
(not skips) under CI's PostgreSQL service, closing VG-1. Bounded: no code
change is in scope unless the test *fails or still skips* — in that case the
finding (and its fix scope) is recorded as a follow-up; this plan does not
blindly patch anything.

## Scope

1. Run the unit suite in CI's PostgreSQL configuration (the existing
   `test.yaml` job) and capture the skip/execute status of the
   `test_app.py:94` test specifically.
2. Attach the CI log excerpt showing the test's outcome (pass/fail/skip).
3. If and only if it still skips or fails: record the root cause and the
  minimal follow-up (e.g., connection-string detection in the skip guard) as
  a new, separately reviewed item — not silently fixed inside this
  validation.

## Non-goals

- Changing the test's assertions or the claim lock implementation.
- Any product change.
- Performance measurement of the lock ([25](25-latency-benchmark.md) is the
  only benchmark in the set).

## Proposed approach

Evidence-gathering only: inspect the CI run's test report for the named test;
if the report does not surface per-test skip status, add the shortest
reporting mechanism the repository's tooling allows (a CI log grep or pytest
verbosity flag) — configuration-only, no test-content change.

## Dependencies & coordination

- Hard dependencies: none.
- Coordination (soft): none.

## Affected components

None (evidence task); at most CI reporting verbosity in
`.github/workflows/test.yaml` — configuration only, and only if needed to
surface the status.

## Data model change & development-reset expectation

N/A — no schema or product change.

## Security considerations

N/A — no credentials beyond the CI job's existing database service; the
connection string in the workflow is a test fixture value already present.

## Rollback

Nothing to roll back beyond reverting a possible reporting-verbosity tweak.

## Testing plan

The plan *is* the test verification: its outcome is the CI log excerpt
(per Scope). The remaining suite must remain green in the same run.

## Acceptance criteria

- [ ] A CI run under the PostgreSQL service shows the advisory-lock test
      executing (not skipped), with the log excerpt attached, **or** the
      skip/failure root cause is documented with a proposed follow-up.
- [ ] The rest of the unit suite is green in the same run.
- [ ] No product code changed.

## Validation evidence to attach on execution

CI run URL; log excerpt naming the test and its status; if applicable, the
documented root-cause note.
