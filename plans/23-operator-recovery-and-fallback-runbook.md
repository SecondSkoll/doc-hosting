# Plan 23 — Operator recovery and fallback runbook

## Status

Proposed — not implemented.

**Plan type:** Documentation/Operations. **Lineage:** new plan created in the
updated-requirements replan (CORE-REL-2's operator-facing "fall back" and
CORE-REL-4's admin-forced recovery had no documentation/operations home).

## Traceability

**Requirements (updated):** CORE-REL-2 (the operator-facing fallback
procedures), CORE-REL-4 ("An admin can force the system to fall back to an
unbroken state").

**Register:** A5 (the reliability cluster's runbook). **Legacy IDs:** none
(the old basis — a deleted working-tree file, state at git `133a78f` — had
no recovery runbook; the old set's rollback sections are deployment-process
rules, not operator procedures).

## Background & evidence

- CORE-REL-2 (verbatim, `updated-requirements.md:64`): "The system can fall
  back to a previous state" — the primitives exist or are planned
  (reversible enable/disable via [01](01-serving-publication-gating-and-version-enablement.md);
  retained-and-recoverable superseded versions via
  [16](16-superseded-version-auto-disable.md); the same-version build
  rollback action via [19](19-build-level-rollback-primitive.md); marker
  re-pointing via [09](09-default-version-marker-redirects-and-root-redirect.md)),
  but no plan owned the **operator procedure** that composes them.
- CORE-REL-4 (verbatim, `:66`): "An admin can force the system to fall back
  to an unbroken state" — no planned artifact; the fail-closed behaviors
  (404 is safe) are the system's own, but the ordered admin-tier sequence
  is this plan's deliverable.
- Observed context: `DESIGN.md:354–361` (no backup/restore mechanism exists
  today — the whole-system restore escalation is explicitly outside this
  plan's four scopes; see Non-goals).

## Decision gates

None. (Infrastructure/provider choices are design gates **G8-class**
recorded here only where the runbook's procedures depend on them; the
whole-system restore escalation is [25](25-backup-and-restore.md)'s scope,
referenced by an excluded appendix.)

## Goal & bounded outcome

An operations how-to (landing in `docs/how-to/` at execution) giving an
operator **executed** recovery procedures at **exactly four core scopes** —
these four are the whole acceptance:

- **(a) Version-level fallback** — disable a bad current version, re-enable
  the previous retained version (capabilities: plans
  [01](01-serving-publication-gating-and-version-enablement.md) and
  [16](16-superseded-version-auto-disable.md)).
- **(b) Same-version build rollback** — the
  [19](19-build-level-rollback-primitive.md) rollback action (capability:
  plan 19).
- **(c) Designation fallback** — re-point `stable`/`default`/`latest`
  markers to a known-good version (capability: plan
  [09](09-default-version-marker-redirects-and-root-redirect.md)).
- **(d) Admin-forced recovery to an unbroken state (CORE-REL-4)** — the
  ordered admin-tier sequence combining (a)–(c) with the fail-closed
  behaviors (404 is safe).

Each procedure names its **prerequisite capabilities**, **actor/privilege**,
**ordered steps**, **verification**, and **recovery of the procedure
itself**. **The whole-system restore escalation is explicitly outside these
four scopes** — an appendix referencing
[25](25-backup-and-restore.md)'s restore procedure, exercised and evidenced
only if plan 25 has landed at execution time; it is not part of this plan's
acceptance.

## Scope

1. The runbook document (an operations how-to under `docs/how-to/` at
   execution), structured as the four procedures above, each with its
   named prerequisite capabilities, actor/privilege, ordered steps,
   verification commands/sequences, and the recovery steps for the procedure
   itself (what to do when the procedure fails or is interrupted).
2. The executed evidence per procedure (Acceptance): each procedure is run
   against a disposable deployment **after its named prerequisite plans have
   landed**, with the recorded outcomes attached.

## Non-goals

- Whole-system restore (backup/restore of control-plane state) —
  [25](25-backup-and-restore.md)'s (referenced only by the excluded
  appendix).
- Creating any new fallback primitive — the runbook composes existing and
  planned capabilities; it adds no mechanism.
- An SLA or recovery-time target (cadences and bounds are operations
  parameters; none is asserted here).

## Proposed approach

Author the runbook as a Diataxis how-to (goal-oriented, prerequisites
stated, ordered actions, verification, recovery) over the four scopes'
named capabilities; execute each procedure against a disposable deployment
once its prerequisites have landed, attaching the recorded evidence. The
procedures use only capability surfaces that exist at execution time — the
runbook names each capability's owning plan and never invents an absent
one.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 01, 02, 09, 16, 19 — the four recovery scopes' prerequisite capabilities.
- Ordering note: the hard dependencies complete first; each procedure's
  executed evidence is recorded against the state its capabilities created
  (a procedure whose capability has not landed is not executed and not
  claimed). No coupled-landing mechanism of any kind exists
  (the [README](README.md) ordering contract).
- Coordination (soft): [25](25-backup-and-restore.md) (referenced only by
  the excluded appendix — exercised and evidenced only if it has landed at
  execution time).

## Affected components

`docs/how-to/` (the runbook page at execution), the execution-time
disposable deployment (evidence only), no product code.

## Data model change & development-reset expectation

N/A — documentation and executed evidence only; the disposable deployment
is reset/torn down per the greenfield baseline.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The procedures operate at admin/maintainer tier exactly as their
  capability plans define (no new privilege is created by documentation).
- The fail-closed behaviors are the safe defaults the procedures lean on:
  a disabled version 404s (404 is safe); a bad build's rollback restores
  byte-identical content; a re-pointed marker always targets an enabled
  version (D3's target-eligibility rule).
- No secrets in the recorded evidence; placeholder hosts on disposable
  infrastructure.

## Rollback

Revert the documentation commit; no product impact. The executed evidence
remains attached as history.

## Testing plan

**Ordering note:** each procedure's executed evidence is recorded after its
named prerequisite plans have landed — the recorded runs state the exact
commit and the capabilities in force. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- **(a) Version-level fallback — executed:** disable a bad current version
  → it 404s → re-enable the previous retained version → it serves; evidence
  recorded (request/response sequences).
- **(b) Same-version build rollback — executed:** the
  [19](19-build-level-rollback-primitive.md) rollback action restores the
  previous build **byte-identically** (fetched-byte comparison); evidence
  recorded.
- **(c) Designation fallback — executed:** re-point `stable`, `default`,
  and `latest` to a known-good version → the marker URLs redirect to the
  re-pointed targets; evidence recorded.
- **(d) Admin-forced recovery — executed:** the ordered admin-tier sequence
  combining (a)–(c) with the fail-closed behaviors (404 is safe) runs
  end-to-end against a deliberately broken fixture; evidence recorded.
- Documentation checks per repository tooling (build with warnings as
  errors, spelling, links) pass over the runbook page.

## Acceptance criteria

- [ ] **Executed proof, not finding-closure:** each of the four procedures
      is **executed against a disposable deployment after its named
      prerequisite plans have landed**, with recorded evidence attached —
      bad version 404s / good version serves / rolled-back build
      byte-identical / markers re-pointed / the admin-forced sequence's
      outcomes. **This plan is not complete until all four have executed
      evidence** — never a documented gap.
- [ ] Each procedure names its prerequisite capabilities, actor/privilege,
      ordered steps, verification, and its own recovery steps.
- [ ] The whole-system restore escalation stays outside the four scopes
      (appendix-only, evidenced only if
      [25](25-backup-and-restore.md) has landed; never part of this
      acceptance).
- [ ] The documentation checks pass with the runbook page.

## Validation evidence to attach on execution

The four executed procedures' recorded evidence (request/response
sequences, byte comparisons, marker redirect captures); the disposable
deployment's recorded state and exact commit; the documentation-check run
output.
