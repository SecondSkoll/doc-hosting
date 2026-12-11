# Plan 19 — Build-level rollback primitive

## Status

Proposed — not implemented.

**Plan type:** Engineering. **Lineage:** new plan created in the
updated-requirements replan (no lineage; the capability was unowned —
CORE-REL-2's "fall back to a previous state" at the build level).

## Traceability

**Requirements (updated):** CORE-REL-2 (the same-version build-level fallback
half; the version-level and designation-level fallbacks are
[01](01-serving-publication-gating-and-version-enablement.md)/[16](16-superseded-version-auto-disable.md)'s
and [09](09-default-version-marker-redirects-and-root-redirect.md)'s — this
plan owns the missing build-level primitive and cites the others as distinct
scopes); supports CORE-REL-4 (the same-version rollback capability the
admin-forced sequence composes).

**Register:** A5 (the reliability cluster's rollback primitive).
**Legacy IDs:** none (the old basis — a deleted working-tree file, state at
git `133a78f` — had no build-rollback item).

## Background & evidence

- CORE-REL-2 (verbatim, `updated-requirements.md:64`): "The system can fall
  back to a previous state" — the planned fallback primitives cover
  versions (reversible enable/disable via 01; superseded versions retained
  and recoverable via 16) and designations (marker re-pointing via 09), but
  **no plan owned the same-version build level**: a successful-but-bad
  *replacement* of a version leaves no path back to the previous build's
  bytes (02's pointer model flips forward; the superseded build is cleaned).
- Verified current behavior: `finalize_upload`
  ([`services.py:477–574`](../doc_hosting/registry/services.py)) registers the
  publication and its membership atomically; the staging/superseded cleanup
  design lands with [02](02-atomic-publication-content-switch.md) (Scope
  item 5).

## Decision gates

None. (The **retention policy bound** — time-bounded or count-bounded — is
a **design gate (G8-class, open)** recorded here: the owner approves or
adjusts the recorded value before execution; changing it changes only the
recorded bound and the tests that read it.)

## Goal & bounded outcome

A retained previous build per (project, language, version) and an authorized
rollback action. [02](02-atomic-publication-content-switch.md)'s pointer
model is extended: after a successful switch, the **superseded build's
pointer is retained** under a bounded retention policy (time-bounded or
count-bounded — the design gate above), and a maintainer/staff-authorized
**rollback action** flips the pointer back to the retained build (one
audited, atomic action). **Scope distinction (recorded, so no other plan's
fallback is conflated with this one):** a *failed* replacement never
switches (02), so rollback addresses **successful-but-bad replacements of
the same version**; version-level fallback (different versions) remains the
disable/re-enable primitives of 01/16; designation-level fallback is 09's
marker re-pointing.

## Scope

1. **Retention policy + cleanup confinement update:** 02's guarded
   staging/superseded cleanup is amended to **skip retained rollback
   targets** (the retention bound governs how long the superseded pointer
   stays deletable); the confinement and audit requirements of 02's cleanup
   are unchanged — the amendment only exempts the retained targets from the
   superseded-build deletion step while their retention is live.
2. **The rollback service function + thin adapter:** one audited, atomic
   action flipping the (project, language, version)'s live pointer back to
   the retained build. The mutation tier is maintainers of the project +
   staff via [07](07-operation-authorization-enforcement.md)'s operation
   table (M8; enforced inside the service function at this plan's own
   landing, fail-closed when identity cannot be resolved).
3. **Retention expiry:** a version whose retention lapses falls back to the
   ordinary forward-re-publish path (the rollback option is gone; the
   request fails with a distinct, actionable error).
4. **Rollback never changes enablement state:** the action flips the
   pointer only — a disabled version stays disabled; a pinned version keeps
   its pins (D3 protection untouched).

## Non-goals

- Version-level or designation-level fallback (01/16/09's scopes — see the
  scope distinction above).
- Any deletion capability (retained targets are **never deleted** while
  retained; expiry only removes the *rollback option*, letting 02's
  ordinary cleanup proceed).
- Multi-build history browsing (exactly one retained previous build per
  (project, language, version) — the bounded retention is not an archive).

## Proposed approach

Extend 02's pointer representation with a retained-pointer slot per
(project, language, version), written in the same finalize transaction that
performs the switch (the superseded build's pointer moves to the retained
slot instead of the cleanup set); the rollback action is a service function
that swaps the live and retained pointers in one transaction, appending the
audit event. The retention bound (the design gate's recorded value) drives
the expiry sweep, which releases the retained target to 02's ordinary
cleanup.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 02, 07 — the pointer model it extends; the tier table its rollback action joins.
- Ordering note: prerequisites 02/07 complete first; its tests publish
  replacement builds through the publication path under whichever
  credential model is live at execution — post-[08](08-minimal-publish-credential-cutover.md)
  the cutover pair, pre-08 the legacy pair — and the recorded run states
  which applied. No coupled-landing mechanism of any kind exists
  (the [README](README.md) ordering contract).
- Coordination (soft): [02](02-atomic-publication-content-switch.md) (its
  cleanup-skip amendment is recorded there as this plan's coordination
  item); [23](23-operator-recovery-and-fallback-runbook.md) (its
  same-version rollback procedure consumes this plan's action — hard edge,
  recorded there).

## Affected components

`doc_hosting/registry/models.py` (the retained-pointer slot + retention
timestamp), `doc_hosting/registry/services.py` (the rollback service
function + tier check; the finalize-transaction retained-slot write; the
retention-expiry sweep; the 02-cleanup skip), `doc_hosting/registry/admin.py`/dashboard
(thin adapter), `tests/unit/`.

## Data model change & development-reset expectation

Schema change: the retained-pointer slot and its retention timestamp per
(project, language, version) — additive on fresh state; no backfill proposed
or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Fail closed: the rollback action requires an authorized maintainer/staff
  identity; a version with no retained target (never replaced, or retention
  expired) fails with the distinct, actionable error — never a guess.
- The rollback never widens access: the retained build's bytes flow through
  the same membership gate and enablement state as any build (a disabled
  version still 404s; a rolled-back build serves only if the version is
  enabled).
- Every action audited with actor attribution; no secrets involved.

## Rollback

Plain revert + reset — this plan adds a capability and installs no guard;
[02](02-atomic-publication-content-switch.md)'s switch semantics are
unchanged when the capability is absent (the retained slot simply stays
empty and the cleanup proceeds as before).

## Testing plan

**Ordering note (state-aware):** its tests publish replacement builds
through the publication path under whichever credential model is live at
execution — post-08 the cutover pair, pre-08 the legacy pair; the recorded
run states which applied. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- Unit (the end-to-end rollback case): publish build B over enabled build
  A for the same (project, language, version) → the rollback action flips
  the pointer → **A serves byte-identically** (compare fetched bytes before
  the replacement publish and after the rollback) → **a forward re-publish
  still works** (the rollback does not wedge the version).
- Unit (retention expiry): with the retention bound lapsing (a
  fixture-shortened bound per the design gate's recorded value), the
  rollback option is removed — the request fails with the distinct,
  actionable error — and the retained target falls to 02's ordinary
  cleanup.
- Unit (tier): an unauthorized identity is rejected fail-closed with no
  pointer change; staff and maintainers of the project succeed with
  attribution.
- Unit (cleanup confinement): 02's guarded cleanup **never deletes a
  retained target** while its retention is live; after expiry it does
  (recorded counts, staging/confinement rules unchanged).
- Unit (enablement orthogonality): rolling back a **disabled** version's
  pointer changes nothing observable (still 404); a **pinned** version keeps
  its pins and its public state through the rollback.
- Every rollback, expiry, and tier rejection appends an audit event with
  actor attribution.
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] After a successful replacement publish (B over A), an authorized
      rollback action restores A **byte-identically** (fetched-byte
      comparison recorded), and a forward re-publish still works afterward.
- [ ] Retention expiry removes the rollback option with a distinct,
      actionable error (the ordinary forward-re-publish path stands).
- [ ] An unauthorized identity is rejected fail-closed; every action is
      audited with actor attribution.
- [ ] The guarded cleanup never deletes a retained target while its
      retention is live (02's confinement and audit requirements
      unchanged).
- [ ] Rollback never changes enablement state (a disabled version stays
      disabled; pins keep protecting).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The retention-bound design-gate value (owner-approved or adjusted); CI run
link with the byte-identical rollback case; audit samples; the 02-cleanup
amendment's confinement test output.
