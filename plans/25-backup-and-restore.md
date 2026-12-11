# Plan 25 — Backup and restore

## Status

Proposed — not implemented.

**Plan type:** Engineering + Operations. **Lineage:** new plan created in the
updated-requirements replan (CORE-REL-2's whole-system restore half and the
observed no-backup gap had no plan).

## Traceability

**Requirements (updated):** supports CORE-REL-2 (the whole-system restore
escalation [23](23-operator-recovery-and-fallback-runbook.md) references)
and CORE-REL-3 (a resilient-object-store option for the topology).

CORE-REL-4 (the admin-forced recovery) is
[23](23-operator-recovery-and-fallback-runbook.md)'s home — recorded here
as an explicit non-claim: its appendix excludes this plan's restore from
that acceptance.

**Register:** A5 (the reliability cluster). **Legacy IDs:** none (the old
basis — a deleted working-tree file, state at git `133a78f` — had no
backup/restore plan; `DESIGN.md:354–361` is the observed gap).

## Background & evidence

- Observed (DESIGN.md facts, `:410–413`): "single-node MicroK8s with hostpath
  storage … no backups" — and `:354–361` (labeled recommendations) names
  **logical PostgreSQL backups** as the recommended backup mechanism and a
  bucket export/replication posture for the object store — cited as
  **guidance, never as a current property**.
- The control plane is a Django application over PostgreSQL with S3 object
  storage (the `postgresql` and `s3` charm integrations, verified in
  [`charm/charmcraft.yaml`](../charm/charmcraft.yaml)) — the state to back
  up is the database plus the bucket.

## Decision gates

None mandatory. **Design gate (G8, open) — the object-store export
mechanism:** bucket versioning + mirror/export tooling available in the
chosen S3 implementation — **verified at execution, not asserted**; the
PostgreSQL logical-backup mechanism follows DESIGN.md's labeled
recommendation (verified at execution against the integrated `postgresql`
charm's capabilities, never assumed).

## Goal & bounded outcome

A working backup/restore pair for the control-plane state: scheduled
**logical PostgreSQL backups** (DESIGN.md's labeled recommendation names
exactly this) plus a **bucket export/replication** mechanism for the object
store (design gate G8: verified at execution, not asserted), a documented
restore procedure, and an **executed restore into a fresh environment with
serving verified** (publications, redirects, audit history intact per the
restore's stated scope; membership re-derived or preserved per the restore
design — recorded).

## Scope

1. **Backups:** the scheduled logical-PostgreSQL backup job (the recorded
   cadence is an operations parameter, never an SLA) and the object-store
   export/replication (the G8 design gate's verified mechanism) — both
   recorded as configuration evidence at execution.
2. **The restore procedure (documentation):** a step-by-step operations
   procedure (prerequisites, actor, ordered steps, verification, recovery
   of the procedure itself) restoring the control plane into a fresh
   environment — its **stated scope** recorded (publications, redirects,
   audit history; membership re-derived or preserved per the restore
   design — recorded).
3. **The executed restore (acceptance):** the procedure is executed
   verbatim into a fresh disposable environment, with serving verified
   against pre-loss fixtures; a failed/interrupted restore's recovery step
   is documented and executed.

## Non-goals

- The four core recovery scopes — [23](23-operator-recovery-and-fallback-runbook.md)'s
  (this plan is the **whole-system** escalation its appendix references).
- HA or topology changes — [26](26-high-availability-topology.md)'s.
- Any historical data migration (the greenfield baseline: the backup pair
  protects future state; there is no pre-existing production data).

## Proposed approach

Configure the scheduled logical-PostgreSQL backup (the DESIGN.md-labeled
recommended mechanism) and the verified bucket export mechanism on a
disposable deployment; author the restore procedure against the recorded
backup artifacts; execute the restore verbatim into a fresh environment and
verify serving (publication fetches, redirect resolution, audit history
queries) against pre-loss fixtures; exercise the failed-restore recovery
step; record deviations as findings with follow-ups.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** none.
- Ordering note: this plan has no prerequisites (placed by theme where soft
  coordinations are satisfiable); the exercise runs against disposable
  deployments only. Soft: [24](24-tls-and-external-ingress-posture.md) (the
  restored environment may adopt the TLS posture — recorded either way). No coupled-landing mechanism of any kind exists (the
  [README](README.md) ordering contract).
- Coordination (soft): [23](23-operator-recovery-and-fallback-runbook.md)
  (its appendix references this plan's restore procedure — exercised and
  evidenced only if this plan has landed at that execution time).

## Affected components

The disposable deployments' backup configuration (scheduled
logical-PostgreSQL backups; the verified bucket export mechanism —
execution-time infrastructure evidence), the restore procedure
(documentation), no product code (the backup/restore pair is configuration
plus procedure; any tooling addition is execution-time utility work,
recorded).

## Data model change & development-reset expectation

N/A — no schema change; the disposable deployments are reset/torn down per
the greenfield baseline.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- **No credentials in any artifact or log** (the backup configuration, the
  restore procedure, the evidence) — connection details are masked;
  negative check recorded.
- The restore procedure is executed against disposable environments only
  (greenfield baseline); it never touches any production system (none
  exists).
- The backup cadence and retention are operations parameters — never an
  SLA, never a claimed durability property.

## Rollback

Tear down the disposable deployments (manual, documented); revert the
restore-procedure documentation if defective. No product impact.

## Testing plan

**Ordering note:** the exercise runs against disposable deployments at
this plan's own landing; the recorded runs state the exact commit and the
G8 design-gate values. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- **A backup is produced on schedule** (recorded artifact: the
  logical-PostgreSQL dump + the bucket export, with the recorded cadence).
- **The restore procedure is executed verbatim** into a fresh disposable
  environment, with serving verified against pre-loss fixtures:
  publications serve (fetched bytes), redirects resolve, audit history
  queries return the pre-loss events — all per the procedure's stated
  scope (membership re-derived or preserved per the recorded restore
  design).
- **A failed/interrupted restore's recovery step is documented and
  executed** (the deliberate interruption, the recovery, the resumed
  verification).
- Deviations are recorded as findings with follow-ups — never silently
  fixed.
- **No credentials appear in any artifact or log** (negative check over the
  recorded evidence).

## Acceptance criteria

- [ ] A backup is produced on schedule (recorded artifact, recorded
      cadence).
- [ ] The restore procedure is executed verbatim into a fresh disposable
      environment **with serving verified against pre-loss fixtures**
      (publications, redirects, audit history per the stated scope; the
      membership design recorded).
- [ ] A failed/interrupted restore's recovery step is documented and
      executed.
- [ ] Deviations are recorded as findings with follow-ups (never silently
      fixed).
- [ ] No credentials appear in any artifact or log.

## Validation evidence to attach on execution

The recorded backup artifacts and cadence; the executed restore procedure
with its verification sequences (fetches, redirect resolutions, audit
queries); the failed-restore recovery run; the findings/follow-ups register;
the no-credential negative check.
