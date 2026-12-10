# Plan 03 — Project ownership and maintainer model

## Status

Proposed — not implemented. Aligned with
[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)
(DECIDED — not implemented).

## Traceability

SC-6 (model half), SC-1 (foundation), RK-3, RC-1.

## Background & evidence

- SC-6: "Projects hold a shared secret, not maintainer/team memberships"
  ([`models.py:34–72`](../doc_hosting/registry/models.py) — `Project` has
  `root_path`, `domain`, `secret_hash`, layout flags and labels only).
  "The inspected admin controls do not enforce project-specific contributor
  permissions" ([`admin.py:72–140`](../doc_hosting/registry/admin.py) —
  staff-only Django admin; the secret rotates through a write-only field).
- RK-3 / RC-1: a shared secret cannot attribute changes to a team or
  individual; who may claim and who may maintain must be defined.
- Every mutation currently audits the project, not an actor
  (`record_audit`, [`services.py:90–99`](../doc_hosting/registry/services.py)).

## Decision gates

[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md) —
DECIDED — not implemented. Its resolution fixes what this plan must not
re-decide: **representation** (local control-plane accounts; **individuals
and teams** may hold project membership; the external-identity-provider
direction is tentative/unselected and creates no present obligation),
**attribution** (every human control-plane mutation authenticates with an
individual local account — local accounts unchanged; publishing is CI-only —
GitHub Actions initially — authenticated with the **deployment bearer token
(kept)** plus a **repository-scoped CI secret**, which **replaces** the old
per-project publishing secret — **not** a third credential (D6,
user-confirmed) — plus self-reported attestation recorded
as **claims, not cryptographic proof**), **grant path** (maintainers
add/remove members for projects they maintain, staff retain global
admin/recovery override; any team member may mutate team rosters — indirect
delegation confirmed intentional; creator privilege is staff-granted per
[D1](decisions/D1-approved-paths.md)), **tiers** (one flat maintainer role;
no owner tier), and the fixed **audit categories** (membership grant/revoke,
roster mutation, binding/credential change, approval — event names are this
plan's deferred implementation detail).

## Goal & bounded outcome

An additive control-plane model implementing D6's decided policy: schema for
local accounts (individuals and teams) and project membership, dashboard
surfaces for granting/revoking membership, and audit attribution of every
grant, revocation, and identity-bearing mutation. This plan delivers the
*model only* — it changes no authorization behavior. Enforcement is
[05](05-project-modification-authorization.md); claim-time rules are
[04](04-claim-authorization-and-approved-paths.md).

## Scope

1. Schema for D6's decided representation: local control-plane accounts for
   **individuals and teams**; membership rows relating a project to
   represented individuals/teams; team members inherit the team's project
   rights. **No implicit membership creation** — the only
   membership-establishing paths are explicit grants and
   [04](04-claim-authorization-and-approved-paths.md)'s D1 claim (which makes
   the creator the project's first maintainer). Exact table shape is an
   engineering option settled at review.
2. Audited grant/revoke of maintainer status through a service function in
   `registry/services.py` with a thin dashboard adapter (project convention:
   rules in services, the admin/dashboard surface as adapter).
3. Actor attribution per D6(b): extend mutation audit payloads to record the
   acting identity — an individual local account for human mutations; CI
   publishes carry the authorised-repository binding identity plus the
   self-reported fields recorded verbatim as **claims, not cryptographic
   proof** — without logging secrets (existing convention: payloads never
   contain secrets, `services.py:93`).
4. Admin visibility: list a project's maintainerships read-only in
   `ProjectAdmin`.

## Non-goals

- Enforcing any permission on any existing operation — [05](05-project-modification-authorization.md).
- Claim-time authorization — [04](04-claim-authorization-and-approved-paths.md).
- The publish-credential cutover itself — replacing the legacy per-project
  secret with the repository-scoped CI secret at the publish endpoints is
  [05](05-project-modification-authorization.md)'s scope (D6's user-confirmed
  model: bearer token kept; the CI secret is a **replacement**, not a third
  credential). This plan changes no authentication behavior.
- Historical migration of any identity data — none exists; the service is not
  deployed.

## Proposed approach

Additive Django models + service functions + admin adapter, mirroring the
existing model conventions (`models.py`: `__repr__`/`__str__`, explicit
constraints, append-only audit via `AuditEvent`). All options that D6 owns
(identity representation, attribution mechanism, grant surface) are consumed,
not chosen, here; the remaining engineering choices (exact table shape, audit
event names) are this plan's deferred details, settled at review.

## Dependencies & coordination

- Hard dependencies: [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md).
- Rollout note: this plan is a **legitimate joint prerequisite of the
  `{04, 05}` release group** (04 and 05 consume this model — see the
  [README](README.md) rollout contract); it completes before the group.
- Coordination (soft): [05](05-project-modification-authorization.md) and
  [04](04-claim-authorization-and-approved-paths.md) consume this model
  immediately after it lands (they deploy as one coupled release); design
  reviews should happen together.

## Affected components

`doc_hosting/registry/models.py` (new membership/attribution models),
`doc_hosting/registry/services.py` (grant/revoke/attribution service
functions), `doc_hosting/registry/admin.py` (adapter), `tests/unit/`.

## Data model change & development-reset expectation

Schema change: new models and relations per D6. Additive on fresh state; no
existing rows to convert and no backfill proposed or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- D6's **context guardrail** governs this model: the service is deployed
  internally and the dashboard is not publicly accessible; the relaxed
  posture (maintainers manage members directly; team-roster indirect
  delegation) is accepted **on that basis only** — no authentication is
  removed and no change to publicly served content is implied.
- Fail closed: an unresolvable or ambiguous identity never widens access; the
  model must allow no membership rather than an implicit one.
- Membership mutations are audited (grant/revoke events); no secrets in
  payloads; membership queries used by later enforcement must not degrade to
  silent-allow on error.
- The write-only secret-rotation convention in `ProjectAdminForm`
  ([`admin.py:54–68`](../doc_hosting/registry/admin.py)) is preserved
  untouched by this plan; its removal is part of
  [05](05-project-modification-authorization.md)'s credential cutover.

## Rollback

This plan is additive and changes **no** authorization behavior on its own
(its acceptance proves the existing suite passes unmodified), so a plain
revert plus the manual development reset above is safe: no guard is removed
because this plan installs none. **Guard-retention note (standing rule
1):** once [04](04-claim-authorization-and-approved-paths.md) and
[05](05-project-modification-authorization.md) have landed **on top of**
this model, rolling *this* plan back is only possible together with those
dependents — and their own fail-closed rollback rules then govern (guards
retained or routes stopped first). Identity data created under the model is
disposable under the same manual reset — never an automatic deletion.

## Testing plan

**Rollout execution: group prerequisite (completes before the deployment
window).** These tests never publish (model/audit level); the plan still
lands before the group per the rollout contract. Owner of post-group
revalidation: none.

- Unit: grant and revoke maintainer status per D6's representation
  (individuals and teams; roster inheritance); each appends exactly one audit
  event carrying the acting identity.
- Unit: attribution appears on a representative mutation's audit payload (the
  exact operation set is 05's scope; asserting one is enough here).
- Unit: admin list shows memberships read-only; no add/delete shortcuts bypass
  the service functions.
- `uv run pytest tests/unit` green; CI run with the PostgreSQL service for the
  constraint-sensitive paths.

## Acceptance criteria

- [ ] A project can hold maintainer memberships for both individuals and
      teams per D6's decided representation (team members inherit the team's
      project rights — indirect delegation intentional), and each
      grant/revoke is individually audited with actor attribution.
- [ ] No authorization behavior changed by this plan alone: publish,
      secret rotation, redirects, layout changes, and migrations behave
      exactly as before landing (verified by the existing suite passing
      unmodified).
- [ ] No membership data exists implicitly — a project with no memberships
      stays fully functional (no fail-open); the sole membership-creating
      paths are explicit grants and [04](04-claim-authorization-and-approved-paths.md)'s
      D1 dashboard claim (creator becomes first maintainer); staff retain
      global admin/recovery override per D6(c).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

D6's resolution (linked); CI run link; the schema decision record
(option chosen and why); audit-event samples for grant/revoke with attribution.
