# Plan 33 — Juju integration validation

## Status

Proposed — not implemented.

**Plan type:** Validation. **Lineage:** formerly plan 21 (renumbered and
amended in the updated-requirements replan; hard dependency on the cutover
declared, state-aware phrasing removed).

## Traceability

**Requirements (updated):** supports CORE-FUNC-4 and CORE-SEC-1 as
recorded evidence (the exercised suite asserts the secured publish/serve
path).

**Legacy IDs:** VG-2 — historical cross-reference only (the old assessment
basis is a deleted working-tree file; state at git `133a78f`).

## Background & evidence

- VG-2: the old assessment's Limitations note "I did not run Juju
  integration tests." Verified: the integration suite exists —
  [`tests/integration/test_publish_flow.py`](../tests/integration/test_publish_flow.py),
  an end-to-end publish-and-serve test whose docstring states its
  prerequisites: "a Juju controller bootstrapped on microk8s
  (`uv run scripts/deploy.py setup`) and run with `-m integration`:
  `uv run pytest tests/integration -v -m integration`."
- The deployment path is current, documented behavior (the charm runs
  `manage.py migrate` before the service starts — repository deployment
  convention; `scripts/deploy.py` manages the lifecycle). No integration run
  has been recorded.
- The suite's **migrated form** (approval-flow pre-claim, the cutover pair +
  approved source binding, negative old-secret assertions, safe non-reserved
  version label, explicit authorized enablement before serve) is
  [08](08-minimal-publish-credential-cutover.md)'s landing scope — this plan
  executes exactly that migrated suite.

## Decision gates

None.

## Goal & bounded outcome

Execute the **migrated** Juju integration suite against the secured system
and record the result — pass or fail — closing VG-2 with evidence. **The
"run whichever suite exists" state-aware phrasing is removed: this plan's
assertion requires the migrated suite** ([08](08-minimal-publish-credential-cutover.md)
lands its fixture migration as its own acceptance; this plan executes the
result and records it). Bounded: run and record; failures produce
documented findings with proposed follow-ups, not in-flight fixes.

## Scope

1. Set up the environment per the suite's own documented prerequisites
   (Juju controller on microk8s via `uv run scripts/deploy.py setup`).
2. Run `uv run pytest tests/integration -v -m integration` and capture the
   full result — against the secured system (the cutover pair, the approval
   pre-claim, the D2-rule-1 explicit enablement).
3. Record the environment (Juju/microk8s versions, deployed charm
   configuration, the exact commit) alongside the result.
4. For any failure: a documented finding (reproducible steps, logs) and a
   proposed follow-up item — separately reviewed; this plan fixes nothing.

## Non-goals

- Modifying the integration suite or the charm. (The suite's
  legacy→new-pair migration is
  [08](08-minimal-publish-credential-cutover.md)'s own landing scope — this
  non-goal stands: this plan executes the migrated suite and never modifies
  it.)
- Production deployment (none exists — greenfield baseline).
- Other validation plans' scopes ([34](34-github-actions-publish-validation.md),
  [31](31-ingress-and-cdn-validation.md), [36](36-build-ready-to-publicly-served-benchmark.md)).

## Proposed approach

Straight execution per the suite's documented prerequisites, against the
secured system; the plan's deliverable is the recorded result and
environment note.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 08 — the migrated suite (08's landing scope) it executes.
- Ordering note: prerequisite 08 (and its chain) completes first; the
  recorded run states the exact commit, the credential model in force (the
  cutover pair), and the suite's migrated state. No coupled-landing mechanism of any kind exists (the [README](README.md)
  ordering contract).
- Coordination (soft): [34](34-github-actions-publish-validation.md) may
  reuse this deployment for its dispatch exercise (noted there as
  optional).

## Affected components

None (validation task against disposable local infrastructure).

## Data model change & development-reset expectation

N/A — no schema change. The deployed environment is disposable development
infrastructure (greenfield baseline); tearing it down afterward is a manual
cleanup step, documented with the run.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The run uses the deployment's own development credentials (set up by
  `scripts/deploy.py`); none are recorded in the evidence — log excerpts must
  mask tokens/secrets per the existing hygiene conventions.
- Local cluster only; no external exposure required.

## Rollback

Tear down the local Juju/microk8s environment (manual, documented). No
repository changes to revert.

## Testing plan

**Ordering note:** the integration suite *is* the test; this plan records
its execution against the secured system (prerequisite 08 landed; the
migrated suite in force; the cutover pair). The recorded result is the
actual observed outcome — **a state-mismatched run is recorded as a
finding, never a fabricated pass**. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

## Acceptance criteria

- [ ] The **migrated** integration suite ran to completion against the
      secured system (the cutover pair, the approval pre-claim, the
      D2-rule-1 explicit enablement), with the full result recorded (pass,
      or failures with reproducible findings) — the environment, exact
      commit, and credential model named in the record; **never a
      fabricated pass**.
- [ ] The environment note (versions, configuration) accompanies the result.
- [ ] No repository file changed.
- [ ] Local environment teardown is documented (manual step, performed or
      scheduled).

## Validation evidence to attach on execution

Run output (masked); environment note; teardown confirmation.
