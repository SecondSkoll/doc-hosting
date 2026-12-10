# D6 — Project ownership and contributor-identity policy

*Derived from RK-3/RC-1 — assessment risk 3 (project-level authorization needs a separate design) and recommendation 1 (define project ownership and per-project maintainer permissions).*

## Status

DECIDED — not implemented.

## Context & evidence

Assessment risk RK-3: "Project-level authorization needs a separate design. A
shared project secret protects an existing claim but cannot identify which
team or individual made a change." SC-6 is Missing: "Projects hold a shared
secret, not maintainer/team memberships"
([`models.py:34–73`](../../doc_hosting/registry/models.py) — `Project` carries
`secret_hash`, layout flags, no membership); "Staff access and possession of a
shared secret are not individual or team authorization"
([`admin.py:71–140`](../../doc_hosting/registry/admin.py)). RC-1: "Define
project ownership and per-project maintainer permissions." Every mutation
currently audits the *project*, not an actor
(`record_audit`,
[`services.py:90–99`](../../doc_hosting/registry/services.py)).

Three plans depend on this record:
[`03`](../03-project-ownership-and-maintainer-model.md) builds the model,
[`05`](../05-project-modification-authorization.md) enforces it, and
[`04`](../04-claim-authorization-and-approved-paths.md) inherits it through its
dependency on 03.

## Owner

Michael P

## Options

Historical assessment-derived options — the selection is recorded by the
markers below and the Resolution. The assessment names no identity provider or
representation, so none is proposed:

1. **Control-plane membership lists** — maintainers/teams are stored rows in
   the control plane (who grants status is part of the decision).
   **Chosen.**
2. **External identity integration** — membership is resolved from an external
   identity provider at decision time; the provider is the owner's choice and
   is deliberately unnamed here. **Superseded by the resolution.**
3. **Role-tiered model** — an explicit owner/maintainer distinction per
   project, with different rights per tier. **Superseded by the
   resolution.**

These combine: the decision must fix the *representation* (individuals, teams,
or both), the *attribution* mechanism (how a publish or mutation identifies its
actor — the shared secret cannot), and the *grant path* (who may make someone
a maintainer, through which audited surface).

## Required output

A written statement of: (a) how individuals and teams are represented on a
project; (b) how a publication or control-plane mutation attributes the acting
identity (the `project_secret` cannot; the deployment bearer token cannot); (c)
who may grant and revoke maintainer status, and the audit event types that
record those grants; (d) whether one tier (owner) holds rights another tier
(maintainer) does not, and which.

## Blocks

Original decision dependencies; plan alignment was applied in the
plans-alignment update (see each plan's *Decision gates*).

- [`03`](../03-project-ownership-and-maintainer-model.md) — ownership and
  maintainer identity model
  (original decision dependency; alignment applied).
- [`05`](../05-project-modification-authorization.md) — project modification
  authorization (original decision dependency; alignment applied).

## Resolution

Approved product decisions; the approved behavior is future policy, not a
description of current implementation.

**(a) Representation.** Local control-plane accounts. **Individuals and
teams** may hold project membership. Initial membership source: local
lists. *Recorded non-binding direction:* an eventual move to an external
identity provider — likely Canonical's new identity provider —
**tentative, unselected**; no present integration, no migration/backfill
obligation; nothing current may depend on it.

**(b) Attribution.** *Humans:* every control-plane mutation authenticates
with an **individual local account** and is attributed to that verified
person; no shared or role logins for mutations. *Automation:*
**publishing is CI-only** (no direct human publishes), **GitHub Actions
only initially**, authenticated by a **repository-scoped CI secret**
(possession proof) **plus self-reported attestation** of repository and
branch-or-tag (the branch is always self-reported; a tag may be reported
instead; the commit hash stays self-reported as today). **These fields are
recorded claims, not cryptographic proof; no verified-identity mechanism
is adopted.** A publish is **prevented and flagged** when: ① the
self-reported repository ≠ the stored authorised-repository binding; ②
the branch/tag is not allowed by the project's configured source-ref
rules (rules **optional**, apply at **acceptance** only, independent of
visibility/enablement; unset = nothing blocked at acceptance); ③ it
replaces an existing version whose recorded source (repo/branch/tag)
mismatches — unless **approved by a maintainer or staff member**, whereupon
the **approved publishing provenance is updated while the version keeps its
identity and URL**. **Confirmed:** a new commit from the *same* source is
an ordinary replacement, not a conflict; and approval of a
source-mismatch replacement **never overrides base authorisation** — ① and
② remain hard rejects.

**Credential model (user-confirmed: "Keep deployment bearer token").**
Publishing authenticates with the **deployment bearer token (kept)** plus
the **repository-scoped CI secret**, which **replaces** the old per-project
publishing secret (`project_secret`) — it is **not** a third credential;
local human accounts are unchanged. **Both publish endpoints — begin and
finalize — authenticate that pair** (today both demand `project_secret`;
the replacement is exact, not additive). The old per-project secret's
removal is **future greenfield implementation work with no
migration/backfill obligation**; the cutover is owned by plan
[`05`](../05-project-modification-authorization.md) (assigned in the
plans-alignment update) — **including the publisher and the current
manual-dispatch workflow's credential rewiring (environment-scoped,
triggers unchanged)** — with the binding/credential data model in plan
[`12`](../12-branch-tag-version-mapping.md); plan
[`13`](../13-publish-triggers-on-merge-and-tag.md) adds only the
**automatic** publish triggers and the protected-ref trigger boundary on
top of 05's already-scoped manual wiring.

**(c) Grant path and credential management.** Project membership
(individuals/teams): **maintainers add/remove members for projects they
maintain; staff retain global admin/recovery override** (supersedes the
earlier staff-only posture). Team rosters: **any team member may
add/remove people**, who inherit the team's project rights — **indirect
delegation confirmed intentional**. Authorised-repository bindings **and
their repo-scoped CI credentials (including rotation)**: **maintainers
and staff**. Replacement-source approvals: **maintainers and staff**.
Creator privilege (per [D1](D1-approved-paths.md)): **staff**
grant/revoke. All grant/revoke/roster/binding/credential/approval changes
are audited with actor attribution. *Categories fixed here: membership
grant/revoke, roster mutation, binding/credential change, approval. Event
names are plan
[`03`](../03-project-ownership-and-maintainer-model.md)'s implementation
details.*

**(d) Tiers.** **One flat maintainer role; no owner tier.**

**Context guardrail.** The service is deployed **internally**; the
dashboard is not publicly accessible; the relaxed posture is accepted **on
that basis only** — no authentication is removed, and no change to
publicly served content is implied.

### Followups (out of scope for this record's update)

- Plans [`03`](../03-project-ownership-and-maintainer-model.md) and
  [`05`](../05-project-modification-authorization.md) (and
  [`04`](../04-claim-authorization-and-approved-paths.md) via 03)
  alignment — **completed in the plans-alignment update.** This record does
  not declare any plan unblocked.
- Stale `OPEN`/`blocked-until-resolved` references in
  [`README.md`](../README.md) and
  [`000-traceability-index.md`](../000-traceability-index.md) — **corrected in
  the plans-alignment update.**
- Deferred details: audit event names; last-member invariants; dashboard
  flows; flag-notification surfacing; approval retry mechanics.
  **Subsumed/assigned:** the "project-secret rotation ownership" question is
  **subsumed** by the user-confirmed credential model above (the legacy
  per-project secret is replaced; its removal has no rotation owner because
  it has no future); the legacy-secret **removal/cutover** is **assigned to
  plan [`05`](../05-project-modification-authorization.md)** (greenfield
  work, no migration/backfill obligation — not an open policy question).
