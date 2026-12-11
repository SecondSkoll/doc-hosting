# D6 — Project ownership and contributor-identity policy

*Derived from RK-3/RC-1 — assessment risk 3 (project-level authorization needs a separate design) and recommendation 1 (define project ownership and per-project maintainer permissions).*

## Status

DECIDED — not implemented.

**Revision banner (§4.3):** Revision proposed per the updated-requirements
precedence — pending owner approval. The amendments below (clause (c)'s
extended categories and the new notification clause) are
requirement-conforming and owner-authorized (§0.3); owner ratification
gates **execution** of the dependent plans (03, 06, 07, 08, 21), never
their drafting or sequencing.
**Register:** A8 (the LT-cluster boundary annotation), A11 (the
notification clause), A13 (the extended tier categories), A14 (the
guardrail re-check boundary).

## Context & evidence

Assessment risk RK-3: "Project-level authorization needs a separate design. A
shared project secret protects an existing claim but cannot identify which
team or individual made a change." SC-6 is Missing: "Projects hold a shared
secret, not maintainer/team memberships"
([`models.py:34–73`](../../doc_hosting/registry/models.py) — `Project` carries
`secret_hash`, layout flags, no membership); "Staff access and possession of
a shared secret are not individual or team authorization"
([`admin.py:71–140`](../../doc_hosting/registry/admin.py)). RC-1: "Define
project ownership and per-project maintainer permissions." Every mutation
currently audits the *project*, not an actor
(`record_audit`,
[`services.py:90–99`](../../doc_hosting/registry/services.py)).

The plans that depend on this record:
[03](../03-project-ownership-and-maintainer-model.md) builds the model,
[07](../07-operation-authorization-enforcement.md) enforces it,
[06](../06-project-registration-and-approval-flow.md)/[08](../08-minimal-publish-credential-cutover.md)
carry the registration/credential machinery, and
[21](../21-maintainer-failure-notifications.md) delivers the notification
contract below ([10](../10-redirects-above-one-version-maintainer-surface.md),
[05](../05-branch-tag-version-mapping.md), and
[17](../17-multi-project-repository-publishing.md) consume it via their
binding rows).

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
   is deliberately unnamed here. **Superseded by the resolution** (and, for
   *reader* identity, superseded by
   [D7](D7-reader-identity-and-read-access-policy.md) — see the clause (a)
   annotation).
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

Original decision dependencies; the updated-requirements replan renumbered
and extended them per the amendment (see each plan's *Decision gates*).

- [03](../03-project-ownership-and-maintainer-model.md) — ownership and
  maintainer identity model (original decision dependency; unchanged).
- [07](../07-operation-authorization-enforcement.md) — operation-authorization
  enforcement (original decision dependency; renumbered/expanded from old
  plan 05's enforcement scope).
- Additionally blocked-on/consumed by
  [06](../06-project-registration-and-approval-flow.md) (the approval flow's
  first-maintainer membership),
  [08](../08-minimal-publish-credential-cutover.md) (the credential pair's
  endpoint enforcement), and
  [21](../21-maintainer-failure-notifications.md) (the notification clause
  below); [10](../10-redirects-above-one-version-maintainer-surface.md),
  [05](../05-branch-tag-version-mapping.md), and
  [17](../17-multi-project-repository-publishing.md) consume it via their
  binding/redirect rows.

## Resolution

Approved product decisions; the approved behavior is future policy, not a
description of current implementation.

**(a) Representation.** Local control-plane accounts. **Individuals and
teams** may hold project membership. Initial membership source: local
lists. *Recorded non-binding direction:* an eventual move to an external
identity provider — likely Canonical's new identity provider —
**tentative, unselected**; no present integration, no migration/backfill
obligation; nothing current may depend on it. **Amendment annotation
(reader identity):** this tentative direction is **superseded where
[D7](D7-reader-identity-and-read-access-policy.md) rules reader identity**
(Canonical Google + Ubuntu SSO for login-required projects); the
**control-plane IdP direction remains tentative**.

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
[08](../08-minimal-publish-credential-cutover.md) (re-pointed by the
updated-requirements replan) — **including the publisher and the current
manual-dispatch workflow's credential rewiring (environment-scoped,
triggers unchanged), the credential-documentation cutover, the
deploy-helper retargeting, and the integration-fixture migration** — with
the binding/credential data model in plan
[05](../05-branch-tag-version-mapping.md); plan
[14](../14-publish-triggers-on-merge-and-tag.md) adds only the
**automatic** publish triggers and the protected-ref trigger boundary on
top of 08's already-scoped manual wiring.

**(c) Grant path, credential management, and the extended mutation
categories (amended per M8).** Project membership
(individuals/teams): **maintainers add/remove members for projects they
maintain; staff retain global admin/recovery override** (supersedes the
earlier staff-only posture). Team rosters: **any team member may
add/remove people**, who inherit the team's project rights — **indirect
delegation confirmed intentional**. Authorised-repository bindings **and
their repo-scoped CI credentials (including rotation)**: **maintainers
and staff**. Replacement-source approvals: **maintainers and staff**.
Registration approval (per [D1](D1-approved-paths.md) as amended):
**staff**. **Categories fixed here, extended per the
updated-requirements precedence (M8) — all maintainers of the project +
staff, audited:** version enable/disable (the
[01](../01-serving-publication-gating-and-version-enablement.md) toggle —
the sole non-human actor being
[16](../16-superseded-version-auto-disable.md)'s approved-stream
automation per D2 rule 3, the recorded system-actor exception); redirect
create/update/delete; `default`-pin set/clear; `stable`/`latest` marker
set/reassign/clear; alias add/delete;
mapping-rule CRUD; allow-rule CRUD; regex-rule CRUD; layout change; path
migration; banner off switch; **retry/refresh actions**
([20](../20-maintainer-refresh-retry-surface.md)); **automation settings**
([16](../16-superseded-version-auto-disable.md)'s retirement setting and
the [15](../15-regex-branch-tag-discovery.md)/[16](../16-superseded-version-auto-disable.md)
automation-approval consent setting). **Project deletion, publication
deletion, project domain change, and the legacy secret rotation (until
[08](../08-minimal-publish-credential-cutover.md) removes it) are recorded
in [07](../07-operation-authorization-enforcement.md)'s operation table as
design gates** (proposed values the owner may adjust; the enforcement
inventory is 07's). Staff retain global admin/recovery override
(unchanged). All grant/revoke/roster/binding/credential/approval/setting
changes are audited with actor attribution. *The fixed and extended
categories are the audit-category policy; event names are plan
[03](../03-project-ownership-and-maintainer-model.md)'s implementation
details.*

**(d) Tiers.** **One flat maintainer role; no owner tier.**

**Notification contract (new clause — the owner-authorized §0.3 ruling,
recorded precisely).** Maintainer failure notifications are delivered to
**a single, configured Mattermost channel** (deployment-configured; its
webhook is deployment configuration, never committed). A **base channel
notification posts always** for an affected project's failure. A maintainer
may **register a Mattermost username** — self-service, optional, edited by
the account holder (staff edit for recovery only; registration is **not**
required of all maintainers); a **registered** maintainer is **directly
@-mentioned** in the channel on failures of projects they maintain. **No
per-project channel URL or override exists; no pings for unregistered
maintainers; no DMs; no email.** Admin (system-health) notifications
**share the approved channel infrastructure with distinct events and
ownership** ([28](../28-admin-alerting-to-mattermost.md): system
broken/unavailable → admins; maintainer pings reserved for
[21](../21-maintainer-failure-notifications.md)'s project-failure events).
Username registration/edit is audited; mention rendering is **sanitized**
(no group-ping — `@channel`/`@here`/`@all` — and no markup injection).
Plan [21](../21-maintainer-failure-notifications.md) implements exactly
this contract; plan [28](../28-admin-alerting-to-mattermost.md) reuses its
channel mechanism for the distinct admin classes.

**Context guardrail (re-checked by this amendment).** The service is
deployed **internally**; the dashboard is not publicly accessible; the
relaxed posture is accepted **for the internal-deployment control plane
only** — no authentication is removed, and no change to publicly served
content is implied. **The boundaries that re-open this guardrail are
named:** public multi-domain serving
([30](../30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)/[31](../31-ingress-and-cdn-validation.md))
and the reader-facing direction
([D7](D7-reader-identity-and-read-access-policy.md)/[41](../41-read-access-gating-login-required-projects.md)
— whose landing records the guardrail re-check as a companion amendment
note).

### Followups (out of scope for this record's update)

- Plans [03](../03-project-ownership-and-maintainer-model.md),
  [07](../07-operation-authorization-enforcement.md),
  [06](../06-project-registration-and-approval-flow.md),
  [08](../08-minimal-publish-credential-cutover.md), and
  [21](../21-maintainer-failure-notifications.md) alignment — **performed
  by the updated-requirements replan** (each plan's *Decision gates*
  consume this record as amended). This record does not declare any plan
  unblocked.
- Owner ratification of this amendment (the §4.3 banner) gates execution of
  the dependent plans — never their drafting or sequencing.
- Deferred details: audit event names; last-member invariants.
  **Assigned by this amendment (adversarial finding 2): the authenticated
  maintainer surface — non-staff login/sessions/CSRF and the
  maintainers-read-only-their-own-projects rule — is plan
  [03](../03-project-ownership-and-maintainer-model.md)'s** (per-flow
  dashboard UX beyond that bounded login/read surface remains deferred).
  **Promoted and assigned by this amendment:**
  "flag-notification surfacing" → **plan
  [21](../21-maintainer-failure-notifications.md)** (as the baseline flag
  surface, additive to channel delivery); "approval retry mechanics" →
  **plan [20](../20-maintainer-refresh-retry-surface.md)**.
  **Subsumed/assigned:** the "project-secret rotation ownership" question is
  **subsumed** by the user-confirmed credential model above (the legacy
  per-project secret is replaced; its removal has no rotation owner because
  it has no future); the legacy-secret **removal/cutover** is **assigned to
  plan [08](../08-minimal-publish-credential-cutover.md)** (greenfield work,
  no migration/backfill obligation — not an open policy question).
