# Plan 29 — Serving-integrity reconciliation

## Status

Proposed — not implemented.

**Plan type:** Engineering + Operations. **Lineage:** new plan created in the
updated-requirements replan (CORE-REL-1's deep verification half — the
periodic check of served against should-be-served — had no plan).

## Traceability

**Requirements (updated):** CORE-REL-1 ("The system checks and verifies what
it is serving") — the deep half; the eligibility/consistency halves are
[01](01-serving-publication-gating-and-version-enablement.md)/[02](02-atomic-publication-content-switch.md)'s.

**Register:** A5 (the reliability cluster's reconciliation half).
**Legacy IDs:** none (the old basis — a deleted working-tree file, state at
git `133a78f` — had no reconciliation plan; 01's per-request re-validation
option was left un-pre-chosen).

## Background & evidence

- CORE-REL-1 (verbatim, `updated-requirements.md:63`): "The system checks
  and verifies what it is serving" — the planned verification covers
  eligibility (01's membership gate) and finalize-time byte verification
  (the existing SHA-256 checks), but the **periodic comparison of what is
  served against what should be served** (the stored digests vs. the
  actually resolvable objects) is unowned.
- [01](01-serving-publication-gating-and-version-enablement.md)'s stored
  finalize-time digests and membership records are the "should be served"
  side of the comparison; the serving path's object resolution is the
  "what is served" side.

## Decision gates

None mandatory. **Design gate (G8, open) — the scheduling mechanism:** a
cron/timer on the deployment or a scheduled CI invocation — recorded before
the exercise; **cadence is an operations parameter, not an SLA**.

## Goal & bounded outcome

A periodic reconciliation that checks **what is served against what should
be served**: the served-object membership (plan 01) and stored digests
(finalize-time verification) vs. the objects actually resolvable at serving
paths. Deliverables: an admin-authorized **reconciliation action/report**
(engineering deliverable) + an operations note for scheduling it (design
gate G8: a cron/timer on the deployment or a scheduled CI invocation;
cadence is an operations parameter, not an SLA).

## Scope

1. The reconciliation report: for each project/version, compare the
   enabled publications' recorded served-object membership and digests
   against the objects resolvable at their serving paths — enumerating
   mismatches (missing member objects, digest mismatches, unexpected
   resolvable keys) per affected key.
2. The admin-authorized action surface: the reconciliation action is
   staff/admin-tier ([07](07-operation-authorization-enforcement.md)'s
   table), audited with attribution.
3. The operations note: scheduling the reconciliation (the G8 design
   gate's recorded mechanism), executing it once with output recorded, and
   the report's consumption path.

## Non-goals

- Automatic repair (the report **enumerates** findings; repair actions are
  the operator's — [23](23-operator-recovery-and-fallback-runbook.md)'s
  procedures where applicable).
- Per-request re-validation (01's un-pre-chosen option remains un-pre-chosen
  — this plan is the periodic check, never a serving-path change).
- An SLA on reconciliation cadence (an operations parameter).

## Proposed approach

A service function walks the enabled publications' recorded membership and
digests, resolves each served key through the actual serving path, and
produces the mismatch report (affected keys enumerated); exposed as an
admin-authorized action with an audited invocation; the operations note
records the G8 scheduling choice and is executed once with output recorded.
A clean run reports zero findings.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 01 — the membership and stored digests its report consumes.
- Ordering note: prerequisite 01 completes first; the exercise runs against
  a disposable deployment, with the recorded run stating the exact commit
  and the G8 design-gate choice. Soft: [27](27-instrumentation-logs-metrics-health.md)
  (the report's findings may surface in its metrics — a soft reporting
  note; this plan's report is its own deliverable). No coupled-landing mechanism of any kind exists (the [README](README.md)
  ordering contract).

## Affected components

`doc_hosting/registry/services.py` (the reconciliation walk + report;
the admin-authorized action + tier check),
`doc_hosting/registry/admin.py`/dashboard (the report surface),
the operations note (documentation at execution), `tests/unit/`.

## Data model change & development-reset expectation

N/A — a read-only reconciliation over 01's landed records; the report is
produced on demand (any report-storage choice is additive and disposable);
no backfill proposed or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The action is admin/staff-tier, audited with attribution (07's table);
  an unauthorized invocation is rejected fail-closed.
- The report enumerates keys and mismatch classes — no object content, no
  secrets.
- The reconciliation is read-only: it never repairs, deletes, or rewrites
  anything.

## Rollback

Plain revert + reset (additive; a read-only capability — no guard is
installed).

## Testing plan

**Ordering note:** the exercise runs against a disposable deployment at
this plan's own landing (after prerequisite 01); the recorded run states the
exact commit and the G8 design-gate choice. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- Unit/exercise (**seeded inconsistency**): a member object removed from
  the bucket out-of-band (and a digest mismatched out-of-band) is
  **reported** by the reconciliation with the affected keys enumerated
  (recorded output).
- Unit/exercise (**clean run**): a clean environment reports **zero
  findings** (recorded output).
- Unit: the action is **admin-authorized** (07's tier) and **audited**; an
  unauthorized identity is rejected fail-closed with no report produced.
- Exercise: the **operations note is executed verbatim once** with the
  report output recorded (the G8 mechanism's scheduling recorded).
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] A **seeded inconsistency** (a member object removed from the bucket,
      or a digest mismatched out-of-band) is **reported** by the
      reconciliation with the affected keys enumerated (recorded output).
- [ ] A clean run reports zero findings (recorded output).
- [ ] The report is admin-authorized (07's tier) and audited; an
      unauthorized identity is rejected fail-closed.
- [ ] The scheduling note is executed verbatim once with output recorded
      (the G8 design-gate mechanism and the cadence parameter recorded —
      never an SLA).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The seeded-inconsistency report (enumerated keys); the clean-run zero-findings
record; the admin-authorization audit samples; the executed operations note
with the scheduling mechanism.
