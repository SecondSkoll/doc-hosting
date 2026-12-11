# Plan 32 — PostgreSQL claim-concurrency test verification

## Status

Proposed — not implemented.

**Plan type:** Validation. **Lineage:** formerly plan 20 (renumbered and
amended in the updated-requirements replan; gains the approval-path
concurrency test).

## Traceability

**Requirements (updated):** supports CORE-CONF-1a (the conflict-prevention
guarantee's concurrency evidence).

**Legacy IDs:** VG-1 — historical cross-reference only (the old assessment
basis is a deleted working-tree file; state at git `133a78f`).

## Background & evidence

- VG-1: the old assessment's local test run reported "268 passed, 1 skipped
  in 234.86s. The skipped test exercises PostgreSQL-specific claim
  concurrency" — verified: [`tests/unit/test_app.py:94`](../tests/unit/test_app.py)
  skips with "the claim advisory lock is only exercised on PostgreSQL" when
  the connection vendor is not PostgreSQL (the local run used the SQLite
  fallback).
- The CI workflow does provision PostgreSQL: the `postgres:16` service
  ([`.github/workflows/test.yaml:29–30`](../.github/workflows/test.yaml))
  with `POSTGRESQL_DB_CONNECT_STRING` wired at `:56`. The gap is *evidence*
  that the test executes (not skips) in that environment — it was never
  checked.
- The **approval-path concurrency property** (CORE-CONF-1a's
  exactly-one-wins guarantee at the approval action) is
  [06](06-project-registration-and-approval-flow.md)'s landing scope — this
  plan adds its **executed evidence** under the same PostgreSQL service.

## Decision gates

None.

## Goal & bounded outcome

Verified evidence that the advisory-lock claim-concurrency test **executes**
(not skips) under CI's PostgreSQL service, **plus** the
**approval-path concurrency test**: two concurrent approvals for the same
root under PostgreSQL → **exactly one succeeds**, no partial state (no
duplicate project row, no partial membership), both outcomes audited.
Bounded: no code change is in scope unless a test *fails or still skips* —
in that case the finding (and its fix scope) is recorded as a follow-up;
this plan does not blindly patch anything.

**Why the hard dependency is 06 and not 08 (reasoning recorded
explicitly):** the exactly-one-wins property belongs to the **approval
action's advisory lock**, which exists at
[06](06-project-registration-and-approval-flow.md)'s landing (06's approval
transaction runs inside `_acquire_claim_lock`,
[`services.py:107–121`](../doc_hosting/registry/services.py), exactly as the
legacy claim did).
[08](08-minimal-publish-credential-cutover.md) **is not required** — it
changes the *denial semantics* (unapproved roots fail at the publish path),
not the lock behavior; the approval-vs-legacy-claim race is 08's own
acceptance item (its cutover's transition race), never this plan's.

## Scope

1. Run the unit suite in CI's PostgreSQL configuration (the existing
   `test.yaml` job) and capture the skip/execute status of the
   `test_app.py:94` test specifically.
2. **The approval-path concurrency test:** two concurrent approvals for the
   same root ([06](06-project-registration-and-approval-flow.md)'s approval
   action) under the same PostgreSQL service — assert exactly one succeeds,
   no partial state (no duplicate project row, no partial membership), both
   outcomes audited.
3. Attach the CI log excerpt showing each test's outcome
   (pass/fail/skip).
4. If and only if a test still skips or fails: record the root cause and the
   minimal follow-up (e.g., connection-string detection in the skip guard)
   as a new, separately reviewed item — not silently fixed inside this
   validation.

## Non-goals

- Changing the tests' assertions or the claim/approval lock implementation.
- Any product change.
- Performance measurement of the lock ([36](36-build-ready-to-publicly-served-benchmark.md)
  is the only benchmark in the set).
- The approval-vs-legacy-claim publish-path race —
  [08](08-minimal-publish-credential-cutover.md)'s own acceptance item
  (this plan tests the approval action's lock, not the publish-path denial).

## Proposed approach

Evidence-gathering only: inspect the CI run's test report for the named
tests; if the report does not surface per-test skip status, add the shortest
reporting mechanism the repository's tooling allows (a CI log grep or
pytest verbosity flag) — configuration-only, no test-content change. The
approval-path concurrency case reuses the same PostgreSQL service
configuration.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 06 — the approval action's advisory lock its concurrency test exercises (08 not required; the publish-path race is 08's own acceptance item, reasoning recorded in the plan).
- Ordering note: prerequisite 06 completes first (the approval-path test
  exercises 06's machinery); the legacy claim-lock evidence itself needs no
  ordering. No coupled-landing mechanism of any kind exists (the
  [README](README.md) ordering contract).
- Coordination (soft): [08](08-minimal-publish-credential-cutover.md) (its
  approval-racing-legacy-claim acceptance item is the *publish-path* race;
  this plan's approval-lock evidence complements it — the boundary is
  recorded in both plans).

## Affected components

None (evidence task); at most CI reporting verbosity in
`.github/workflows/test.yaml` — configuration only, and only if needed to
surface the status.

## Data model change & development-reset expectation

N/A — no schema or product change.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

N/A — no credentials beyond the CI job's existing database service; the
connection string in the workflow is a test fixture value already present.

## Rollback

Nothing to roll back beyond reverting a possible reporting-verbosity tweak.

## Testing plan

**Ordering note:** the plan *is* the verification; the approval-path test
runs after prerequisite 06's landing, under the same CI PostgreSQL
configuration. No coupled-landing mechanism of any kind exists
(the [README](README.md) ordering contract).

- The legacy claim-concurrency test executes (not skips) under CI's
  PostgreSQL service, with the log excerpt attached.
- **The approval-path concurrency test:** two concurrent approvals for the
  same root under PostgreSQL → exactly one succeeds, no duplicate project
  row, no partial membership, both outcomes audited.
- The rest of the unit suite is green in the same run.

## Acceptance criteria

- [ ] A CI run under the PostgreSQL service shows the advisory-lock test
      executing (not skipped), with the log excerpt attached, **or** the
      skip/failure root cause is documented with a proposed follow-up.
- [ ] **The approval-path concurrency test passes:** two concurrent
      approvals for the same root under PostgreSQL → **exactly one
      succeeds**, no partial state (no duplicate project row, no partial
      membership), both outcomes audited — with the log excerpt attached
      (or its root cause documented with a proposed follow-up).
- [ ] The rest of the unit suite is green in the same run.
- [ ] No product code changed.

## Validation evidence to attach on execution

CI run URL; log excerpts naming both tests and their statuses; if
applicable, the documented root-cause note and the 06-vs-08 reasoning
boundary record.
