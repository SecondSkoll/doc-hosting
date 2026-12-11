# Plan 26 — High-availability topology

## Status

Proposed — not implemented.

**Plan type:** Engineering + Operations. **Lineage:** new plan created in the
updated-requirements replan (CORE-REL-3 had no plan; the observed
single-node gap is DESIGN.md's fact).

## Traceability

**Requirements (updated):** CORE-REL-3 ("The system is highly available").

**Register:** A5 (the reliability cluster's HA half). **Legacy IDs:** none
(the old basis — a deleted working-tree file, state at git `133a78f` —
recorded no HA plan; DESIGN.md's facts are the observed evidence).

## Background & evidence

- Observed (DESIGN.md facts, `:410–413`): "single-node MicroK8s with hostpath
  storage … one API unit" — the availability gap this plan closes is a
  recorded fact, not an inference.
- Observed (the charm's shape, [`charm/charmcraft.yaml`](../charm/charmcraft.yaml)):
  a 12-factor FastAPI application with `s3` + `postgresql` integrations — the
  stateless-serving option (multiple API units) is a topology question the
  exercise verifies, never assumes.

## Decision gates

None mandatory. **Design gate (G8, open) — the chosen topology from
source-supported options:**

- (a) **multiple stateless API units behind the
  [24](24-tls-and-external-ingress-posture.md) ingress** (the charm is a
  12-factor FastAPI app; presigned URLs and serving are stateless apart
  from the control plane; **multi-unit behavior is verified at execution,
  not assumed**);
- (b) **a resilient PostgreSQL** (an HA-capable deployment of the integrated
  `postgresql` charm — option to verify at execution);
- (c) **a resilient object store** (an HA variant or replication per
  [25](25-backup-and-restore.md)'s mechanism).

The **recorded target states exactly what availability property the exercise
asserts** (e.g., "serving and the versions API remain available and correct
through the loss of one API unit") — no unbounded "HA" claim is made, and
the exercise **preserves the origin separation ([24](24-tls-and-external-ingress-posture.md)'s landing criteria: the control-plane host and every content host — public, gated-dedicated, preview — stay distinct through the topology changes and induced failures; the availability exercise never re-couples them)**. The
target must **enumerate every stateful dependency's failure domain**
(the API tier, PostgreSQL, the object store): each is either covered by a
measured failure exercise or recorded unmet (adversarial finding 13 — a
target covering only the API tier while PostgreSQL or the store remains a
single point of failure does not close CORE-REL-3).

## Goal & bounded outcome

Design, deploy (disposable), and **measure** an availability topology
closing the observed gap (single-node, one API unit).

## Scope

1. The topology design record: the chosen option(s) from the G8 gate's list,
   the recorded availability target, and the deployment plan for the
   disposable exercise.
2. The deployment: the recorded topology on disposable infrastructure.
3. The measured exercise: induce the named failure(s) and measure
   availability/correctness through the window against the recorded target.
4. The topology runbook (deploy → induce → measure → recover → teardown) —
   executed verbatim with outcomes recorded.

## Non-goals

- Production infrastructure commitments (disposable infrastructure only; no
  provider capability is asserted beyond what the exercise demonstrates).
- An SLA (the recorded target is the exercise's assertion scope, not a
  service-level agreement).
- The TLS posture — [24](24-tls-and-external-ingress-posture.md)'s (this
  plan fronts it); the backup/restore pair — [25](25-backup-and-restore.md)'s.

## Proposed approach

Record the G8 design-gate choice and the availability target **before** the
exercise; deploy the recorded topology on disposable infrastructure; induce
the named failure (e.g., one API unit removed) and measure the request
success rate and correctness through the window; exercise a second named
failure mode from the design gate the same way; run the topology runbook
verbatim; record deviations as findings with follow-ups. **The requirement
row closes only against the recorded target, or is recorded unmet with a
named remediation follow-up.**

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 24 — the multi-unit topology fronts the TLS ingress posture.
- Ordering note: prerequisite 24 completes first; the exercise runs against
  disposable deployments, with the recorded runs stating the exact commit
  and the G8 design-gate values. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).
- Coordination (soft): [25](25-backup-and-restore.md) (a resilient object
  store may adopt its replication mechanism — recorded either way);
  [38](38-capacity-validation-250-projects-10-versions.md) (if the capacity
  exercise targets the HA topology, that plan records it either way).

## Affected components

The disposable deployment's topology configuration (execution-time
infrastructure evidence), the topology design record and runbook
(documentation at execution), no product code unless a measured failure
surfaces a defect (recorded as a finding with a follow-up, never an in-flight
fix).

## Data model change & development-reset expectation

N/A — topology configuration and documentation only; the disposable
deployment is reset/torn down per the greenfield baseline.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The exercise operates on disposable infrastructure only; placeholder
  hosts; no secrets in recorded evidence.
- The availability measurement records request success rates and
  correctness outcomes — no load beyond the recorded target's workload is
  generated (no accidental load-testing of shared infrastructure).

## Rollback

Tear down the disposable deployment (manual, documented); revert the design
record/runbook if defective. No product impact.

## Testing plan

**Ordering note:** the exercise runs against a disposable deployment at
this plan's own landing (after prerequisite 24); the recorded runs state
the exact commit, the G8 design-gate choices, and the availability target.
No coupled-landing mechanism of any kind exists (the
[README](README.md) ordering contract).

- **The recorded topology is deployed** and the design record's target is
  stated (e.g., "serving and the versions API remain available and correct
  through the loss of one API unit").
- **The named failure is induced and measured:** the request success rate
  and correctness (responses vs. expected content) are recorded through
  the failure window, compared against the recorded target — recorded
  numbers, never an unbounded "HA" claim.
- **A second named failure mode from the design gate is exercised the same
  way.**
- **The topology runbook is executed verbatim** (deploy → induce → measure →
  recover → teardown) with outcomes recorded.
- **Deviations become findings with follow-ups** — never silently fixed.
- The requirement row closes only against the recorded target, or is
  recorded unmet with a named remediation follow-up.

## Acceptance criteria

- [ ] The recorded target **covers every stateful dependency's failure
      domain — the API units, PostgreSQL, and the object store** (adversarial
      finding 13): the exercise either induces each named failure (and
      measures through the window) or records the corresponding state of
      CORE-REL-3 **unmet** for the uncovered domain with a named
      remediation follow-up — a target that exercises only the API tier
      while single-unit PostgreSQL or the object store remains is not a
      closing target.
- [ ] The exercise runs the recorded topology, induces the named failure
      (e.g., one API unit removed), and **measures** availability/correctness
      through the window (request success rate and correctness vs. the
      recorded target — recorded numbers, no unbounded "HA" claim).
- [ ] A second named failure mode from the design gate is exercised the
      same way.
- [ ] The topology runbook is executed verbatim with outcomes recorded.
- [ ] Deviations are recorded as findings with follow-ups (never silently
      fixed).
- [ ] **The requirement row closes only against the recorded target, or is
      recorded unmet with a named remediation follow-up** (never closed on
      raw topology assertions).

## Validation evidence to attach on execution

The G8 design-gate choices and the recorded availability target; the
measured exercise data (success rates, correctness comparisons) for both
failure modes; the executed runbook with outcomes; the findings/follow-ups
register.
