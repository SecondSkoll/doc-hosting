# Plan 31 — Ingress and CDN validation

## Status

Proposed — not implemented.

**Plan type:** Validation. **Lineage:** formerly plan 24 (renumbered and
amended in the updated-requirements replan; executes the extended
multi-domain runbook per A14).

## Traceability

**Requirements (updated):** CORE-FUNC-1 (the multi-domain serving
exercise), HV-CONF-2a; supports HV-CONF-2 (the move-routing validation).

**Register:** A14. **Legacy IDs:** VG-5 (execution half; runbook co-owned by
[30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)) —
historical cross-reference only (the old assessment basis is a deleted
working-tree file; state at git `133a78f`).

## Background & evidence

- VG-5: the old assessment's Limitations note "I did not run … an external
  ingress/CDN." SC-4's open half: "Routing an example such as
  `ubuntu.com/<project>/docs/` to this service still depends on external
  ingress configuration, which was not tested."
- The runbook this plan executes is
  [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)'s
  deliverable (prerequisites, a concrete ingress configuration example, a
  request sequence, the CDN observations to record — **extended with the
  six-domain per-domain routing examples and request sequences**).

## Decision gates

None. (The environment, the placeholder hosts, and the gathered web-team
criteria are execution-time evidence inputs per
[30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)'s
extension — nothing is invented here.)

## Goal & bounded outcome

Execute 30's runbook verbatim — including the six-domain per-domain request
sequences — against a disposable deployment and record the results:
routing works as the runbook's sequence asserts, and CDN/cache behavior on
publish and redirects is observed and recorded — closing VG-5's execution
half with evidence.

## Scope

1. Execute every runbook step in order, recording each request/response
   outcome (project page, version page, post-move redirect, unknown-root
   404) — **including the origin-separation negatives
   [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)'s
   runbook now carries, for the surfaces that exist at this plan's
   landing**: `/manage` and the maintainer surface are unreachable on
   every docs host, and no documentation is served on a control-plane
   host (public projects' shared paths unchanged). **Gated projects'
   dedicated content origins do not exist at this plan's landing**
   ([41](41-read-access-gating-login-required-projects.md) is later — a
   forward pointer, never asserted here; the runbook's gated-topology
   entries are provisional documentation for 41's later exercise, and
   **41 owns the full gated-origin proof on the routing that has already
   landed**).
2. **Execute the per-domain request sequences for the six named domains**
   (placeholder hosts on disposable infrastructure) exactly as the extended
   runbook defines them, recording each domain's outcomes against the
   gathered web-team criteria.
3. Record the CDN-freshness observations the runbook names (time-to-serve
   of a newly published build behind the cache; redirect cache behavior).
4. Any deviation from the runbook's expected outcomes is a documented finding
   with a proposed follow-up — no in-flight infrastructure fixes.

## Non-goals

- Authoring or changing the runbook — 30's (hard dependency).
- Production ingress changes (none exist; greenfield baseline — disposable
  development infrastructure only).
- Latency benchmarking against a target — [36](36-build-ready-to-publicly-served-benchmark.md)
  (this plan records *observations*, not pass/fail against a gate).

## Proposed approach

Run the runbook as written — including its multi-domain extension — attach
results to this plan and cross-link them into 30's evidence.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 30, 24 — the runbook it executes; and the production origin separation whose landed control-plane/docs-host routing this plan's separation negatives exercise (24's landing criteria prove the routing; 03's host-aware mounts are supplied transitively via 24's own hard edge on 03).
- Ordering note: prerequisites 30 and 24 complete first; the exercise runs against
  a disposable deployment, with the recorded run stating the exact commit.
  Soft: [33](33-juju-integration-validation.md)/[34](34-github-actions-publish-validation.md)
  (may share the disposable deployment — noted, not required). No coupled-landing mechanism of any kind exists (the
  [README](README.md) ordering contract).

## Affected components

None (validation task against disposable external infrastructure).

## Data model change & development-reset expectation

N/A — no schema change. All deployed state is disposable development
infrastructure; teardown afterward is a manual, documented step.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The ingress example binds placeholder hosts on a disposable cluster; TLS
  per [24](24-tls-and-external-ingress-posture.md)'s posture where a domain
  requires it.
- No secrets in recorded evidence (hosts, paths, statuses, and timings only).

## Rollback

Tear down the disposable ingress/CDN/deployment (manual, documented). No
repository changes to revert.

## Testing plan

**Ordering note:** the exercise runs after prerequisites 30 and 24
complete first, against a disposable deployment; the recorded run states
the exact commit and the gathered criteria. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- The runbook's request sequence *is* the test; its recorded outcomes are
  the deliverable — including the **six-domain per-domain sequences**.
- The unit suite is unaffected.

## Acceptance criteria

- [ ] Every runbook step executed with its outcome recorded (including the
      post-move redirect and unknown-root 404).
- [ ] **The origin-separation negatives recorded (for the surfaces that
      exist at this plan's landing):** the control-plane routes are
      unreachable on content hosts, and no docs are served on the
      control-plane host. **Gated-origin assertions are [41](41-read-access-gating-login-required-projects.md)'s
      own acceptance** (forward pointer — this plan does not assume 41).
- [ ] **The per-domain request sequences for the six named domains executed
      per the extended runbook**, each domain's outcomes recorded against
      the gathered web-team criteria (A14).
- [ ] CDN observations on publish and redirect freshness are recorded.
- [ ] Deviations (if any) are documented findings with proposed follow-ups,
      not silent fixes.
- [ ] No repository file changed by this validation.

## Validation evidence to attach on execution

The completed runbook with recorded outcomes (including the six-domain
sequences); the gathered web-team criteria as the exercise's evidence input;
the ingress configuration used; teardown note.
