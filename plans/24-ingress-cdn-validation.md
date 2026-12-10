# Plan 24 — Ingress and CDN validation (VG-5)

## Status

Proposed — not implemented.

## Traceability

VG-5 (execution half; runbook co-owned by
[19](19-path-move-preservation-and-ingress-validation.md)).

## Background & evidence

- VG-5: the assessment's Limitations note "I did not run … an external
  ingress/CDN." SC-4's open half: "Routing an example such as
  `ubuntu.com/<project>/docs/` to this service still depends on external
  ingress configuration, which was not tested."
- The runbook this plan executes is
  [19](19-path-move-preservation-and-ingress-validation.md)'s deliverable
  (prerequisites, a concrete ingress configuration example, a request
  sequence, and the CDN observations to record).

## Decision gates

None.

## Goal & bounded outcome

Execute 19's runbook verbatim against a disposable deployment and record the
results — routing works as the runbook's sequence asserts, and CDN/cache
behavior on publish and redirects is observed and recorded — closing VG-5's
execution half with evidence.

## Scope

1. Execute every runbook step in order, recording each request/response
   outcome (project page, version page, post-move redirect, unknown-root
   404).
2. Record the CDN-freshness observations the runbook names (time-to-serve of
   a newly published build behind the cache; redirect cache behavior).
3. Any deviation from the runbook's expected outcomes is a documented finding
   with a proposed follow-up — no in-flight infrastructure fixes.

## Non-goals

- Authoring or changing the runbook — 19's (hard dependency).
- Production ingress changes (none exist; greenfield baseline — disposable
  development infrastructure only).
- Latency benchmarking against a target — [25](25-latency-benchmark.md)
  (this plan records *observations*, not pass/fail against a number; no
  number exists to meet — see [D5](decisions/D5-rapid-serving-latency-target.md)).

## Proposed approach

Run the runbook as written; attach results to this plan and cross-link them
into 19's evidence.

## Dependencies & coordination

- Hard dependencies: [19](19-path-move-preservation-and-ingress-validation.md)
  (the runbook must exist first).
- Coordination (soft): [22](22-github-actions-publish-validation.md) /
  [21](21-juju-integration-validation.md) (may share the disposable
  deployment); [25](25-latency-benchmark.md) (its measurements may reuse the
  same environment topology — noted, not required).

## Affected components

None (validation task against disposable external infrastructure).

## Data model change & development-reset expectation

N/A — no schema change. All deployed state is disposable development
infrastructure; teardown afterward is a manual, documented step.

## Security considerations

- The ingress example binds placeholder hosts on a disposable cluster; TLS
  per the how-to's guidance when a runner traverses an untrusted network.
- No secrets in recorded evidence (hosts, paths, statuses, and timings only).

## Rollback

Tear down the disposable ingress/CDN/deployment (manual, documented). No
repository changes to revert.

## Testing plan

The runbook's request sequence *is* the test; its recorded outcomes are the
deliverable. The unit suite is unaffected.

## Acceptance criteria

- [ ] Every runbook step executed with its outcome recorded (including the
      post-move redirect and unknown-root 404).
- [ ] CDN observations on publish and redirect freshness are recorded.
- [ ] Deviations (if any) are documented findings with proposed follow-ups,
      not silent fixes.
- [ ] No repository file changed by this validation.

## Validation evidence to attach on execution

The completed runbook with recorded outcomes; the ingress configuration used;
teardown note.
