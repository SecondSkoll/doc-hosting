# Plan 25 — Publish-to-visible latency benchmark (VG-6)

## Status

Proposed — not implemented. Aligned with
[D5](decisions/D5-rapid-serving-latency-target.md) (DECIDED — not
implemented, measurement-first policy; numerical target deliberately
deferred).

## Traceability

VG-6, PB-3 (latency half).

## Background & evidence

- VG-6: the assessment's Limitations note "I did not run … a latency
  benchmark," and PB-3's rating is "Unverified; consistency risk … there is no
  measured publish-to-visible latency or cache-freshness target" (uploads
  write URL-shaped keys serving reads directly —
  [`services.py:303–312`](../doc_hosting/registry/services.py); serving at
  [`server.py:323–337`](../doc_hosting/server.py)).
- [D5](decisions/D5-rapid-serving-latency-target.md) is DECIDED — not
  implemented with a **measurement-first policy**: the metric is **finalize →
  public availability** (the time from a successful `finalize` call to the
  new build being servable at its URLs, excluding CI docs-build time and
  human waiting time); thresholds, percentiles, measurement environment, and
  pass/fail criteria are **deliberately deferred** — "measure first, set
  target later." This plan is reframed accordingly as **measure-and-report**;
  no target gate is satisfied or asserted (D5's explicit instruction).

## Decision gates

[D5](decisions/D5-rapid-serving-latency-target.md) — DECIDED — not
implemented. Its resolution **supersedes its own original required-output
demand** for concrete thresholds and pass/fail criteria: this plan gathers
evidence; it does not pass or fail against a number.

## Goal & bounded outcome

A recorded benchmark of **finalize → public availability** latency (D5's
metric; cache-freshness is out — D5's option 2 was superseded), run against a
stated disposable environment, reporting raw measurements **without a
pass/fail verdict** — closing VG-6 and giving the owner the evidence from
which targets will later be set (D5's measurement-first policy).

## Scope

1. Define the measurement workload/environment (object sizes, deployment
   topology, concurrency) as **engineering proposals attached to the results
   for owner review** — D5 deliberately defers the environment to this plan's
   proposal.
2. Measure D5's metric: time from successful `finalize` to the new build
   being servable at its URLs, excluding CI docs-build time and human
   waiting time.
3. Record raw measurements and distribution summaries — **no verdict exists
   to record** (deferred by D5).
4. Observed pathologies (e.g., long-tail finalize-to-visible times) are
   recorded findings with proposed follow-ups — this plan measures; it does
   not optimize.

## Non-goals

- Setting or asserting any target — deliberately deferred by D5; no number
  is proposed, asserted, or implied by this plan.
- Making serving faster (any optimization is a separate, future task informed
  by the results).
- The consistency half of PB-3 — [02](02-atomic-publication-content-switch.md)
  (soft-recommended before this benchmark so results reflect the intended
  architecture; see coordination below).

## Proposed approach

A repeatable measurement script/procedure against a disposable deployment,
run after (or alongside) 02: benchmarking against 01's model alone is valid
but 02's staging/pointer design is the intended end-state, so a
post-02 run is the recommended configuration — recorded as a soft
recommendation, not a hard gate.

## Dependencies & coordination

- Hard dependencies: [D5](decisions/D5-rapid-serving-latency-target.md).
- Coordination (soft): [02](02-atomic-publication-content-switch.md)
  (recommended-before, non-blocking: re-run after 02 lands);
  [24](24-ingress-cdn-validation.md) (may share the environment topology).

## Affected components

None in the repository (benchmark tooling may be added as a test/utility
script at execution time — that addition is in this plan's implementation
scope, not the product's serving path).

## Data model change & development-reset expectation

N/A — no schema change; measurements target disposable development
infrastructure.

## Security considerations

- The benchmark publishes to a disposable deployment with the existing
  credential gate; no secrets in recorded results.
- Workload generation must not degrade into an accidental load test of shared
  infrastructure — **this plan's recorded workload/environment proposal**
  (an engineering proposal; D5's environment clause is deliberately deferred)
  bounds it; disposable-only.

## Rollback

Tear down the disposable environment (manual, documented); remove any
temporary benchmark script. No product impact.

## Testing plan

The benchmark *is* the test: its recorded run, raw measurements, and the
workload/environment proposal are the deliverable — **no verdict exists**
(D5 defers it). The unit suite is unaffected. **Rollout execution:
before-group or after-group (never inside the deployment window):** the
benchmark publishes against the disposable deployment while publishing
works — no benchmark run is valid inside the `{04, 05}` window (the
[README](README.md) rollout contract). The recorded run configuration
states which side applied and the credential
model in force; a second run on the other side is **non-gating** and yields
a second raw dataset — no verdict
either way (D5's deferral is untouched).

## Acceptance criteria

- [ ] The benchmark ran in the recorded proposed environment, measuring D5's
      metric (finalize → public availability, excluding CI docs-build and
      human waiting time).
- [ ] Raw measurements and distribution summaries are attached **with no
      pass/fail verdict** (none exists — D5 defers it), and the workload/
      environment proposal is attached for owner review.
- [ ] The run configuration (with or without 02 landed; which side of the
      `{04, 05}` group applied and the credential model in force) is stated
      in the results.
- [ ] No product behavior changed.

## Validation evidence to attach on execution

D5's resolution (linked); the benchmark procedure/script reference; raw
measurements and the workload/environment proposal for owner review.
