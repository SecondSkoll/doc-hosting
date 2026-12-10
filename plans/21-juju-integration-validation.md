# Plan 21 — Juju integration validation (VG-2)

## Status

Proposed — not implemented.

## Traceability

VG-2.

## Background & evidence

- VG-2: the assessment's Limitations note "I did not run Juju integration
  tests." Verified: the integration suite exists —
  [`tests/integration/test_publish_flow.py`](../tests/integration/test_publish_flow.py),
  an end-to-end publish-and-serve test whose docstring states its
  prerequisites: "a Juju controller bootstrapped on microk8s
  (`uv run scripts/deploy.py setup`) and run with `-m integration`:
  `uv run pytest tests/integration -v -m integration`."
- The deployment path is current, documented behavior (the charm runs
  `manage.py migrate` before the service starts — repository deployment
  convention; `scripts/deploy.py` manages the lifecycle). No integration run
  has been recorded.

## Decision gates

None.

## Goal & bounded outcome

Execute the Juju integration suite against a locally deployed environment and
record the result — pass or fail — closing VG-2 with evidence. **State-aware
evidence:** against the actual pre-01 baseline the current suite is valid
unchanged (legacy pair, claim-by-first-publish, immediate serving); after the
`{04, 05}` group the run exercises
[05](05-project-modification-authorization.md)'s migrated suite (05 owns the
fixture/suite rework — this plan executes it, never modifies it), and the
recorded result is the actual observed outcome — a state-mismatched run is
recorded as a finding, **never a fabricated historical pass**. Bounded: run
and record; failures produce documented findings with proposed follow-ups,
not in-flight fixes.

## Scope

1. Set up the environment per the suite's own documented prerequisites
   (Juju controller on microk8s via `uv run scripts/deploy.py setup`).
2. Run `uv run pytest tests/integration -v -m integration` and capture the
   full result.
3. Record the environment (Juju/microk8s versions, deployed charm
   configuration) alongside the result.
4. For any failure: a documented finding (reproducible steps, logs) and a
   proposed follow-up item — separately reviewed; this plan fixes nothing.

## Non-goals

- Modifying the integration suite or the charm. (The suite's
  legacy→new-pair migration is
  [05](05-project-modification-authorization.md)'s own scope — this non-goal
  stands, and it is exactly why this plan can still execute: it runs
  whichever suite exists at execution time, recording the state that
  applied.)
- Production deployment (none exists — greenfield baseline).
- Other validation plans' scopes ([22](22-github-actions-publish-validation.md),
  [24](24-ingress-cdn-validation.md), [25](25-latency-benchmark.md)).

## Proposed approach

Straight execution per the suite's documented prerequisites; the plan's
deliverable is the recorded result and environment note.

## Dependencies & coordination

- Hard dependencies: none.
- Coordination (soft): [22](22-github-actions-publish-validation.md) may
  reuse this deployment for its dispatch exercise (noted there as optional);
  [05](05-project-modification-authorization.md) owns the suite's
  legacy→new-pair migration (this plan executes the migrated suite after the
  cutover — the after-group integration revalidation against the actual
  baseline — and records the state that applied).

## Affected components

None (validation task against disposable local infrastructure).

## Data model change & development-reset expectation

N/A — no schema change. The deployed environment is disposable development
infrastructure (greenfield baseline); tearing it down afterward is a manual
cleanup step, documented with the run.

## Security considerations

- The run uses the deployment's own development credentials (set up by
  `scripts/deploy.py`); none are recorded in the evidence — log excerpts must
  mask tokens/secrets per the existing hygiene conventions.
- Local cluster only; no external exposure required.

## Rollback

Tear down the local Juju/microk8s environment (manual, documented). No
repository changes to revert.

## Testing plan

**Rollout execution: before-group or after-group (this plan publishes
through `scripts/publish.py` inside the integration suite — never inside
the `{04, 05}` deployment window; the [README](README.md) rollout
contract).** The integration suite *is* the test; the plan records its
execution, state-aware: the run records **which suite state applied** (the
pre-01 baseline suite as-is, or post-cutover
[05](05-project-modification-authorization.md)'s migrated suite: dashboard
pre-claim, new pair, safe non-reserved version, explicit enablement) and the
exact commit. A result observed against a state the deployed suite does not
match is recorded as a finding with its follow-up — **never relabeled or
fabricated as a historical pass**. The unit suite is unaffected.

## Acceptance criteria

- [ ] The integration suite ran to completion against the documented local
      deployment, with the full result recorded (pass, or failures with
      reproducible findings) — **against whichever suite state applied
      (pre-01 baseline as-is / post-cutover 05-migrated), named in the
      record, never a fabricated historical pass**.
- [ ] The environment note (versions, configuration) accompanies the result.
- [ ] No repository file changed.
- [ ] Local environment teardown is documented (manual step, performed or
      scheduled).

## Validation evidence to attach on execution

Run output (masked); environment note; teardown confirmation.
