# Plan 27 — Instrumentation: logs, metrics, health

## Status

Proposed — not implemented.

**Plan type:** Engineering. **Lineage:** new plan created in the
updated-requirements replan (CORE-REL-5's observability half had no plan;
the audit half is [03](03-project-ownership-and-maintainer-model.md)/[07](07-operation-authorization-enforcement.md)'s).

## Traceability

**Requirements (updated):** CORE-REL-5 ("The system provides logs and
observability accessible to admins of the system") — the observability
half; the operation-history half is the audit trail
([03](03-project-ownership-and-maintainer-model.md)/[07](07-operation-authorization-enforcement.md)).

**Register:** A5 (the reliability cluster's observability half).
**Legacy IDs:** none (the old basis — a deleted working-tree file, state at
git `133a78f` — recorded no instrumentation plan; `DESIGN.md:410–413`'s
"no monitoring" is the observed gap).

## Background & evidence

- Observed (DESIGN.md facts, `:410–413`): "single-node MicroK8s … no
  monitoring" — the observability gap is a recorded fact.
- DESIGN.md's labeled recommendations name a structured-logging posture,
  a metrics set (request rates/latency, upload-session outcomes), and a
  Juju-ecosystem observability integration — cited as **guidance, never as
  current properties**; this plan implements and verifies its chosen
  subset.
- The append-only audit trail is current code (read-only in the admin,
  per DESIGN.md's facts) — it remains the operation history; this plan adds
  runtime observability only.

## Decision gates

None mandatory. **Design gate (G8, open) — the emission mechanism:**
application-level structured logging + a metrics endpoint in the FastAPI
app vs. a charm-level integration — recorded before the exercise; a
Juju-ecosystem observability integration (named in DESIGN.md's
recommendations) is a **recorded option for the collection side, never a
claimed property**.

## Goal & bounded outcome

The service emits **structured request logs** and **operational metrics**
(the named set: request rates/latency, upload-session outcomes — from
DESIGN.md's labeled recommendation, implemented and verified here), and its
health signal is consumable by an external checker. The append-only audit
trail remains the operation history (plans 03/07) — this plan adds runtime
observability only.

## Scope

1. **Structured request logs:** every request logs a structured record
   (method, path, outcome, latency; no secrets, no payload content) — the
   emission mechanism per the G8 design gate.
2. **Operational metrics (the named set):** request rates and latency, and
   upload-session outcomes (begun/finalized/failed/expired counts) —
   exposed through the recorded mechanism (an in-app metrics endpoint or
   the charm-level integration, per the gate's recorded choice).
3. **The health signal:** the existing health endpoint is verified
   consumable by an external checker, including its degraded-state
   behavior.
4. The collection-side option (Juju-ecosystem integration) is recorded as
   an option — never required, never claimed.

## Non-goals

- Changing the audit trail (03/07's append-only operation history stands;
  this plan adds no operation records).
- Alerting — [28](28-admin-alerting-to-mattermost.md)'s (it consumes this
  plan's signals — hard edge, recorded there).
- Any SLA on metric latency or log retention (operations parameters,
  never asserted here).

## Proposed approach

Record the G8 design-gate choice (emission mechanism) before the exercise;
implement the structured logging and the named metrics set in the chosen
surface (application-level or charm-level); verify the health signal's
degraded-state behavior with a forced-degraded fixture (e.g., storage
unreachable); record a request window's logs and metrics as evidence; run
the negative checks (no secrets in logs/metrics).

## Dependencies & coordination

- **Prerequisites (hard dependencies):** none.
- Ordering note: this plan has no prerequisites (placed by theme where soft
  coordinations are satisfiable); its exercise runs against a disposable
  deployment or the local service per the recorded mechanism. No coupled-landing mechanism of any kind exists (the
  [README](README.md) ordering contract).
- Coordination (soft): [28](28-admin-alerting-to-mattermost.md)
  (**hard-depends on this plan**: it alerts on this plan's signals — the
  edge is recorded there); [29](29-serving-integrity-reconciliation.md)
  (its report may surface in this plan's metrics — soft note, 29's report
  is its own deliverable).

## Affected components

`doc_hosting/server.py` or the charm layer (the recorded emission
mechanism), `doc_hosting/registry/services.py` (the upload-session outcome
counters' hooks), the health endpoint (verified, not redesigned),
`tests/unit/` (log/metric assertions), the disposable deployment
(evidence).

## Data model change & development-reset expectation

N/A — logging/metrics emission only (any counter storage is additive and
disposable); no backfill proposed or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- **No secrets in logs or metrics** (negative test over the recorded
  evidence: tokens, secrets, and credential material never appear).
- Log fields carry method/path/outcome/latency — no request payloads, no
  session manifests, no served content.
- The metrics endpoint (if in-app) is unauthenticated by design for the
  internal checker only — its exposure posture is recorded with the gate's
  choice; no secrets flow through it.

## Rollback

Revert the commits; the service returns to its pre-instrumentation logging
posture. No guards are installed (standing rule 1 not engaged).

## Testing plan

**Ordering note:** the exercise runs at this plan's own landing against the
recorded mechanism's surface (disposable deployment or local service); the
recorded run states the exact commit and the G8 design-gate choice. No coupled-landing mechanism of any kind exists (the
[README](README.md) ordering contract).

- Unit/exercise: a recorded request window shows **structured logs for
  every request** (method, path, outcome, latency) and the **named metrics
  changing as asserted** (request rates/latency; upload-session outcome
  counters moving through a begun → finalized sequence).
- Exercise (**degraded state**): a forced-degraded state (e.g., storage
  unreachable) is **reflected in the health signal** (the external
  checker observes the degraded state) and **recovers** when the
  degradation clears.
- Negative test: the recorded logs and metrics contain **no secrets**
  (grep over the evidence for credential material — zero).
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] A recorded request window shows structured logs for every request and
      the named metrics (request rates/latency, upload-session outcomes)
      changing as asserted.
- [ ] The health signal reflects a forced-degraded state (e.g., storage
      unreachable) and recovers.
- [ ] No secrets appear in any log line or metric (negative test).
- [ ] The G8 design-gate choice is recorded before the exercise; the
      collection-side integration (if chosen) is exercised, never merely
      claimed.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The recorded G8 design-gate choice; the request-window log/metric evidence;
the degraded-state health record and its recovery; the no-secrets negative
check; CI run link.
