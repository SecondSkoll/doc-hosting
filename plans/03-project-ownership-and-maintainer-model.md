# Plan 03 — Project ownership and maintainer model

## Status

Proposed — not implemented. Aligned with
[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)
(DECIDED — not implemented, amended per the updated-requirements
precedence — revision pending owner approval).

**Plan type:** Engineering. **Lineage:** kept plan 03 (amended in the
updated-requirements replan; no renumbering).

## Traceability

**Requirements (updated):** CORE-AC-1/2/3, CORE-SEC-4, CORE-REL-5 (the
attribution/audit half), CORE-ACC-2 (the accessible-local-account half);
supports CORE-CONF-1 (the membership model the approval flow creates
through), CORE-SEC-2 (the individual-account model), CORE-SEC-3 (the
admin-identity surface).

**Register:** A13-adjacent (the model the tier table reads). **Legacy
IDs:** SC-6 (model half), SC-1 (foundation), RK-3, RC-1 — historical
cross-reference only (the old assessment basis is a deleted working-tree
file; state at git `133a78f`). Hosts the storage for the optional
Mattermost-username profile field that
[21](21-maintainer-failure-notifications.md)'s notification contract
consumes.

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
DECIDED — not implemented, amended per the updated-requirements
precedence; its clause (c) now includes the version enable/disable
category with [16](16-superseded-version-auto-disable.md)'s automation as
the recorded system-actor exception. Its resolution fixes what this plan
must not re-decide: **representation** (local control-plane accounts; **individuals
and teams** may hold project membership; the external-identity-provider
direction is tentative/unselected and creates no present obligation —
**superseded where [D7](decisions/D7-reader-identity-and-read-access-policy.md)
rules reader identity**; the control-plane IdP direction remains
tentative),
**attribution** (every human control-plane mutation authenticates with an
individual local account — local accounts unchanged; publishing is CI-only —
GitHub Actions initially — authenticated with the **deployment bearer token
(kept)** plus a **repository-scoped CI secret**, which **replaces** the old
per-project publishing secret — **not** a third credential (D6,
user-confirmed) — plus self-reported attestation recorded
as **claims, not cryptographic proof**), **grant path** (maintainers
add/remove members for projects they maintain, staff retain global
admin/recovery override; any team member may mutate team rosters — indirect
delegation confirmed intentional; registration approval is a staff action
per [D1](decisions/D1-approved-paths.md) as amended — the creator-privilege
concept is **superseded** by the approval flow, recorded in D1 and never
restated as live policy here), **tiers** (one flat maintainer role;
no owner tier), and the fixed **audit categories** (membership grant/revoke,
roster mutation, binding/credential change, approval — event names are this
plan's deferred implementation detail).

## Goal & bounded outcome

An additive control-plane model implementing D6's decided policy: schema for
local accounts (individuals and teams) and project membership, surfaces for
granting/revoking membership, and audit attribution of every grant,
revocation, and identity-bearing mutation — **plus the authenticated
maintainer surface those surfaces ride on** (Scope item 6, per the
adversarial review's finding 2): non-staff login, session handling, and
CSRF on a dedicated surface, with a **read-scoping** rule (maintainers see
only their own projects' records). This plan delivers the *model and its
authentication surface* — it changes no **existing** authentication
behavior (the publish endpoints and the staff admin gate are unchanged)
and adds no mutation-authorization (tier enforcement is
[07](07-operation-authorization-enforcement.md)'s). The
registration/approval flow is
[06](06-project-registration-and-approval-flow.md)'s machinery, whose
adapters ride this plan's surface.

## Scope

1. Schema for D6's decided representation: local control-plane accounts for
   **individuals and teams**; membership rows relating a project to
   represented individuals/teams; team members inherit the team's project
   rights. **No implicit membership creation** — the only
   membership-establishing paths are explicit grants and
   [06](06-project-registration-and-approval-flow.md)'s D1 approval flow
   (which makes the requester the project's first maintainer). Exact
   table shape is an engineering option settled at review.
2. Audited grant/revoke of maintainer status through a service function in
   `registry/services.py` with a thin adapter on its authenticated maintainer
   surface (project convention: rules in services, the maintainer surface
   and the staff admin as adapters).
3. Actor attribution per D6(b): extend mutation audit payloads to record the
   acting identity — an individual local account for human mutations; CI
   publishes carry the authorised-repository binding identity plus the
   self-reported fields recorded verbatim as **claims, not cryptographic
   proof** — without logging secrets (existing convention: payloads never
   contain secrets, `services.py:93`).
4. Admin visibility: list a project's maintainerships read-only in
   `ProjectAdmin`.
5. **Notification profile (storage only):** the local account schema gains
   the optional **Mattermost-username field** (self-service editable, per
   the owner-authorized notification contract recorded in D6's amended
   clause) — additive, no authorization change. This plan only hosts the
   storage: the field's notification semantics, its
   registration/edit-permission rules (self-service; staff recovery edit),
   and its sanitization behavior are
   [21](21-maintainer-failure-notifications.md)'s acceptance, never this
   plan's.
6. **The authenticated maintainer surface (adversarial finding 2; the
   surface later plans' thin adapters authenticate against):** login and
   session handling for **non-staff maintainers** on a dedicated
   authenticated surface, with CSRF enforced on it, so the M8
   maintainers-of-the-project tiers are exercisable by maintainers at all.
   Today the only human surface is the staff-only Django admin at
   `/manage/` ([`urls.py:44`](../doc_hosting/django_project/urls.py),
   [`admin.py:3`](../doc_hosting/registry/admin.py)) — without this
   surface, an implementer must either make maintainers `is_staff`
   (exposing every project's admin views) or ship services no maintainer
   can reach. **Mechanism (design gate, proposed): a separate
   authenticated surface** (its own route, session, and CSRF) so non-staff
   maintainers never receive Django-admin views; **the staff-only Django
   admin remains unchanged for staff** (the explicit choice: the admin is
   *not* reused for maintainers). **Origin isolation (adversarial review
   round 2, finding 1 — fixed requirement): the maintainer surface (and
   the recorded `/manage` admin) is served from an origin distinct from
   every served-documentation origin** — served documentation content is
   maintainer/CI-controlled arbitrary HTML/JS, and script in one
   project's pages must never share an origin with the control-plane
   surfaces (the same-origin attack reads CSRF tokens and session
   cookies); local/test separation (this plan's localhost-bound surface)
   and the operational TLS/ingress posture are
   [24](24-tls-and-external-ingress-posture.md)'s landing scope (the
   named owner: 24's exercises prove the control-plane host and the docs
   host are distinct, that `/manage` and this surface are unreachable on
   the docs host, and that no documentation is served on the
   control-plane host — a forward pointer to 24's own acceptance, never
   an assertion of this plan's landing) — the
   **requirement** this plan lands is the enforceable boundary: the
   surface's origin, cookie scope, and route space are disjoint from the
   served-content origin (the local/test boundary this plan can own, with
   the production mechanism a design gate). **Read-scoping rule (fixed): a
   maintainer reads only their own projects' records** — memberships,
   audit events, binding metadata (never credential material), and their
   own request/session records; cross-project reads are denied
   fail-closed with negative tests. Surface registration/permission-
   assignment UX beyond this bounded login/read contract remains a
   deferred detail.

## Non-goals

- Enforcing any permission on any existing operation —
  [07](07-operation-authorization-enforcement.md).
- The registration/approval flow —
  [06](06-project-registration-and-approval-flow.md) creates projects and
  first-maintainer memberships through this model (06's adapters ride this
  plan's authenticated surface).
- Mutation-tier enforcement —
  [07](07-operation-authorization-enforcement.md)'s (the surface adds
  **no** mutation authority; it authenticates and read-scopes only).
- The publish-credential cutover itself — replacing the legacy per-project
  secret with the repository-scoped CI secret at the publish endpoints is
  [08](08-minimal-publish-credential-cutover.md)'s scope (D6's
  user-confirmed model: bearer token kept; the CI secret is a
  **replacement**, not a third credential). This plan changes no
  **existing** authentication behavior (the publish endpoints and the
  staff admin gate are unchanged); the maintainer surface adds a **new**
  authenticated surface, it alters none.
- The notification delivery mechanism —
  [21](21-maintainer-failure-notifications.md)'s (this plan hosts the
  profile field's storage only).
- Historical migration of any identity data — none exists; the service is
  not deployed.

## Proposed approach

Additive Django models + service functions + admin adapter, mirroring the
existing model conventions (`models.py`: `__repr__`/`__str__`, explicit
constraints, append-only audit via `AuditEvent`). All options that D6 owns
(identity representation, attribution mechanism, grant surface) are consumed,
not chosen, here; the remaining engineering choices (exact table shape, audit
event names) are this plan's deferred details, settled at review.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** D6 — the identity/representation policy it models (as amended; owner ratification of the amendment gates execution, never this plan's drafting).
- Ordering note: prerequisite D6; this plan lands before
  [06](06-project-registration-and-approval-flow.md) and
  [07](07-operation-authorization-enforcement.md), both of which create
  or enforce through this model and its authenticated surface. Its tests
  never publish (model/audit level); they are **state-aware
  pre/post-[08](08-minimal-publish-credential-cutover.md)** where a
  publication-path fixture exists, and the recorded run states which
  credential model applied. No coupled-landing mechanism of any kind
  exists (the [README](README.md) ordering contract).
- Coordination (soft): [06](06-project-registration-and-approval-flow.md)
  and [07](07-operation-authorization-enforcement.md) consume this model
  immediately after it lands; design reviews should happen together.
  [21](21-maintainer-failure-notifications.md) consumes the profile field
  and the membership rows this plan stores (hard edge on this plan,
  recorded there).

## Affected components

`doc_hosting/registry/models.py` (new membership/attribution models; the
optional Mattermost-username profile field on the local account schema),
`doc_hosting/registry/services.py` (grant/revoke/attribution service
functions), the dedicated maintainer-surface route/session handling
(Scope item 6; `doc_hosting/django_project/urls.py`-adjacent wiring), and
**`doc_hosting/server.py`** — the host-aware mounting of `/manage`
([`server.py:304–308`](../doc_hosting/server.py)) and the maintainer
surface **is this plan's component**: the local/test boundary this plan
lands keeps the control-plane routes off the served-content origin, and
the production host routing itself is
[24](24-tls-and-external-ingress-posture.md)'s landing (its acceptance
owns the deployed separation; a forward pointer, never this plan's
acceptance),
`doc_hosting/registry/admin.py` (staff adapter, unchanged in kind),
`tests/unit/`.

## Data model change & development-reset expectation

Schema change: new models and relations per D6, **plus the optional
Mattermost-username profile field on the local account schema** (Scope
item 5 — additive, no authorization change). Additive on fresh state; no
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
  [08](08-minimal-publish-credential-cutover.md)'s cutover.
- **Origin isolation (adversarial review round 2, finding 1):** served
  documentation content is arbitrary maintainer/CI-controlled HTML/JS;
  the maintainer surface and the recorded `/manage` admin must live on an
  origin distinct from every served-documentation origin, with
  host-only-scoped cookies and a same-origin policy (CORS/CSRF) that
  blocks cross-origin credentialed requests from served-content origins —
  otherwise script in project A's pages could drive project B's
  mutations with a logged-in maintainer's session (falsifying
  read-scoping and 07's cross-project claim).
- **The maintainer surface's security posture:** CSRF enforced on every
  authenticated non-staff request; sessions are per-identity (no shared
  or role logins, per D6(b)); **read-scoping fails closed** — an
  unresolvable membership never widens a read, and a cross-project read
  is denied without leaking existence (the same denial shape as the
  membership gate's 404 convention); the surface never renders credential
  material (binding secrets stay hashed and unreadable); the staff-only
  Django admin's built-in gate is unchanged.

## Rollback

This plan is additive and changes **no** authorization behavior on its own
(its acceptance proves the existing suite passes unmodified), so a plain
revert plus the manual development reset above is safe: no guard is removed
because this plan installs none. **Guard-retention note (standing rule
1):** once [06](06-project-registration-and-approval-flow.md) and
[07](07-operation-authorization-enforcement.md)/[08](08-minimal-publish-credential-cutover.md)
have landed **on top of** this model, rolling *this* plan back is only possible together with those
dependents — and their own fail-closed rollback rules then govern (guards
retained or routes stopped first). Identity data created under the model is
disposable under the same manual reset — never an automatic deletion.

## Testing plan

**Ordering note (state-aware):** these tests never publish
(model/audit level); the plan lands before 06/07 per the ordering
contract, and any publication-path fixture is **state-aware
pre/post-[08](08-minimal-publish-credential-cutover.md)** with the
recorded run stating which credential model applied. No coupled-landing
mechanism of any kind exists (the [README](README.md) ordering
contract).

- Unit: grant and revoke maintainer status per D6's representation
  (individuals and teams; roster inheritance); each appends exactly one audit
  event carrying the acting identity.
- Unit: attribution appears on a representative mutation's audit payload (the
  exact operation set is [07](07-operation-authorization-enforcement.md)'s
  scope; asserting one is enough here).
- Unit: admin list shows memberships read-only; no add/delete shortcuts
  bypass the service functions.
- Unit: the optional Mattermost-username profile field stores, updates, and
  clears on the local account (storage round-trip only — the field's
  notification semantics and edit-permission rules are
  [21](21-maintainer-failure-notifications.md)'s acceptance, never
  asserted here).
- Unit (**the maintainer surface**): a **non-staff** maintainer account can
  log in to the dedicated surface, hold a session, and be CSRF-protected
  (a state-changing request without the CSRF token is rejected); a staff
  account's Django-admin access is unchanged; the surface exposes no
  Django-admin views to non-staff identities.
- Unit (**read-scoping negatives**): a maintainer of project A reading
  project B's memberships/audit/binding metadata is **denied
  fail-closed** (no cross-project leak, existence not confirmed); an
  unauthenticated reader of the surface is rejected; the denial shape
  leaks no credential material.
- Unit (**origin-isolation negatives**): script served from a project's
  documentation content cannot read the maintainer surface's CSRF token
  or session cookies (cross-origin credentialed requests from
  served-content origins are blocked by the recorded cookie scope and
  same-origin policy); a cross-origin credentialed mutation request from
  a served-content origin is rejected (no `Access-Control-Allow-Origin`
  permitting served-content origins with credentials); the maintainer
  surface's cookies are host-only scoped to the control-plane origin.
- `uv run pytest tests/unit` green; CI run with the PostgreSQL service
  for the constraint-sensitive paths.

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
      path in the landed surface is an explicit grant (verified at this
      plan's own landing: the model allows no other).
      [06](06-project-registration-and-approval-flow.md)'s D1 approval flow
      later adds its own membership-creating path — recorded and asserted
      there (a forward pointer, never asserted here); staff retain global
      admin/recovery override per D6(c).
- [ ] **The authenticated maintainer surface exists and is reachable by
      non-staff maintainers:** login + session handling + CSRF on the
      dedicated surface (a CSRF-less state-changing request is rejected);
      the staff-only Django admin is unchanged; non-staff identities never
      receive Django-admin views.
- [ ] **Read-scoping holds:** a maintainer reads only their own projects'
      records (memberships, audit events, binding metadata — never
      credential material); a cross-project read is denied fail-closed
      (negative test), and no denial path leaks existence or secrets.
- [ ] **Content-origin isolation holds:** the maintainer surface (and the
      recorded `/manage` admin) is served from an origin distinct from
      every served-documentation origin, with host-only cookies and a
      same-origin policy that blocks cross-origin credentialed requests
      from served-content origins — script in any project's served pages
      can neither read a session/CSRF token nor drive a mutation on the
      maintainer surface (negative test).
- [ ] The optional Mattermost-username profile field exists on the local
      account schema, stores/updates/clears per account, and authorizes
      nothing by itself (no authorization change; semantics owned by
      [21](21-maintainer-failure-notifications.md)).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

D6's resolution (linked — including the amended clause (c) categories
and the notification-contract clause); CI run link; the schema decision
record (option chosen and why); audit-event samples for grant/revoke with
attribution; the maintainer-surface and read-scoping test evidence.
