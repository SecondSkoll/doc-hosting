# Plan 06 — Project registration and approval flow (preparatory, inert)

## Status

Proposed — not implemented. Aligned with
[D1](decisions/D1-approved-paths.md) (DECIDED — not implemented, amended per
the updated-requirements precedence — revision pending owner approval).

**Plan type:** Engineering (additive, inert). **Lineage:** supersedes the
claim-model scope of old plan 04 (split in the updated-requirements replan;
the publish-path consequence of old 04 lands in
[08](08-minimal-publish-credential-cutover.md)).

## Traceability

**Requirements (updated):** CORE-CONF-1 (the registration-request machinery),
CORE-CONF-1a (conflict prevention evaluated at approval), CORE-CONF-2 (the
approval machinery — its **enforcement** becomes true only at
[08](08-minimal-publish-credential-cutover.md)), CORE-AC-2 (approval is a
staff-authorized control-plane action), CORE-SEC-2/3 (staff-only approval;
unauthenticated/unauthorized identities rejected), CORE-ACC-2 (the
request-submission half: a maintainer registers self-service through
[03](03-project-ownership-and-maintainer-model.md)'s authenticated
maintainer surface; this plan's request/approval adapters ride that
surface as thin adapters).

**Register:** A1 (approval vs D1), A18 (the "easily" interpretation for
CORE-CONF-1's submission half: self-service submission through
[03](03-project-ownership-and-maintainer-model.md)'s authenticated maintainer
surface). **Legacy IDs:** the claim-scope of SC-1,
RK-3, RC-1 — historical cross-reference only (the old assessment basis is a
deleted working-tree file; state at git `133a78f`).

## Background & evidence

- CORE-CONF-2 (verbatim, `updated-requirements.md:33`): "An admin must
  approve a new project and the path on which it is served" — the decided
  D1 claim model (claims take effect immediately, gated by a staff-authorised
  creator privilege, no per-claim approval) conflicts with it; D1 is amended
  per the updated-requirements precedence to a **request/approval flow**
  (see Decision gates).
- Verified current behavior (the state this plan lands on): the API's bearer
  gate ([`server.py:210–245`](../doc_hosting/server.py),
  `_require_publish_token` at `:135–144`) precedes
  `_resolve_project_for_publication`/`_claim_root`
  ([`services.py:123–158`](../doc_hosting/registry/services.py),
  `:202–241`), which enforces only shadow/nesting/foreign-ancestor rules;
  the first publish to an unclaimed root **claims** it (claim-by-first-
  publish) — the legacy claim route. The foreign-ancestor rule is
  possession-based today: a root nested under an existing project requires
  the **ancestor's** secret ([`services.py:222–231`](../doc_hosting/registry/services.py)).
- The advisory claim-lock serialization (`_acquire_claim_lock`,
  [`services.py:107–121`](../doc_hosting/registry/services.py)) exists and
  is PostgreSQL-exercised by
  [32](32-postgresql-claim-concurrency-test-verification.md).

## Decision gates

[D1](decisions/D1-approved-paths.md) — DECIDED — not implemented, **amended
per the updated-requirements precedence** (revision pending owner approval).
The amended clause (b) replaces the creator-privilege immediate-claim model
with a **registration request/approval flow**: an authenticated maintainer
submits a registration request (root path, optional domain, repository
intent); **an admin (staff) approves the project and the path**; approval
creates the project and the requester's first-maintainer membership in one
audited transaction; rejection is recorded with its reason; the structural
shadow/nesting/foreign-ancestor constraints evaluate at approval; **nested
requests remain a staff-only action**. The creator-privilege concept is
superseded by the approval flow (recorded in D1). **Enforcement boundary
(stated exactly):** the approval flow's machinery lands first as a
preparatory, **inert** capability (this plan); denial of unapproved publish
roots takes effect only at [08](08-minimal-publish-credential-cutover.md)'s
cutover — until then the legacy claim route remains the current verified
behavior. This plan consumes D1-as-amended and re-decides nothing.

## Goal & bounded outcome

D1-as-amended's registration machinery lands **additively and inertly**: a
maintainer submits a registration request (path, optional domain, repository
intent) through [03](03-project-ownership-and-maintainer-model.md)'s
authenticated maintainer surface; an admin (staff) approves → project +
first-maintainer membership (via [03](03-project-ownership-and-maintainer-model.md)'s
model) in one audited transaction, with the structural shadow/nesting
constraints and the advisory claim-lock serialization evaluated at approval;
rejection recorded with reason; nested registrations are staff-only actions.
**Legacy publish behavior is untouched:** the legacy pair keeps working
and claim-by-first-publish still exists for every root that exists today
(current verified behavior). This plan delivers the request/approval
machinery plus one protective state for the rows that machinery creates:
per the adversarial review's finding 1, an approval-created project would
otherwise be **hijackable in the 06→08 window** — its row is created with
no secret, so any holder of the deployment-wide bearer token (every
project's CI) could publish to the approved root first and the legacy
adoption branch ([`services.py:146–157`](../doc_hosting/registry/services.py),
finalize's twin at `:513–520`) would set *their* secret on it and keep it.
The approval transaction therefore creates each approved project in a state
the legacy route **cannot adopt** (Scope item 5) — a bounded, strictly-safer
addition that changes no pre-existing root's behavior.

**Explicit non-claims (honesty about the intermediate state):** this plan
**does not deny any publish root** — an unapproved path (pending, rejected,
or never requested) remains claimable and publishable via the legacy route
exactly as today. The approval **guarantee** of CORE-CONF-2 becomes true
only at [08](08-minimal-publish-credential-cutover.md)'s cutover (its
acceptance owns the pending/rejected/never-requested publish negatives);
this plan's acceptance **never** asserts approved-path enforcement. The
after-06 security state is **today's behavior for every pre-existing root**
(nothing is weakened, nothing falsely asserted) **plus one strictly-safer
difference**: an approval-created project row is born **unadoptable** — the
legacy authentication paths reject it with a distinct 403 (Scope item 5) —
so a newly approved root cannot be taken over by another bearer-token
holder while the legacy pair is still live, and becomes publishable only
at [08](08-minimal-publish-credential-cutover.md)'s cutover under the new
pair (see the [README](README.md) safe-intermediate-states note).

## Scope

1. **Registration request surface:** an authenticated maintainer submits a
   registration request through [03](03-project-ownership-and-maintainer-model.md)'s
   authenticated maintainer surface — root path, optional domain,
   repository intent — as a stored request record (self-service submission;
   no staff action needed to submit). Request submission is audited with
   actor attribution.
2. **Approval flow** (submitted through and administered on
   [03](03-project-ownership-and-maintainer-model.md)'s authenticated
   surface — the thin adapters this plan references): a staff (admin)
   approval action approves the request,
   creating the project **and** the requester's first-maintainer membership
   in one audited transaction ([03](03-project-ownership-and-maintainer-model.md)'s
   model). The structural shadow/nesting/foreign-ancestor constraints
   evaluate **at approval** (a request that would conflict is rejected with
   its reason), and the advisory claim-lock serialization
   (`_acquire_claim_lock`, [`services.py:107–121`](../doc_hosting/registry/services.py))
   serializes concurrent approvals for the same root. Rejection is recorded
   with its reason on the request record, audited with actor attribution.
3. **Nested requests are staff-only actions** per D1-as-amended: a request
   for a root beneath another project's root is submitted and approved only
   by staff (a non-staff nested request is rejected — the base approval rule
   applies to every request; staff status never substitutes for any check
   and no admin bypass is approved).
4. **Legacy-path inertness (the bounded outcome's core):** the approval
   flow creates projects and memberships **only**, changes no pre-existing
   publish behavior, and installs no guard on any pre-existing route: the
   legacy claim-by-first-publish route, the legacy pair at both publish
   endpoints, and every existing publish behavior are untouched — an
   unapproved path behaves exactly as before this plan landed, and the
   existing publish suite passes unmodified.
5. **The approved-row unadoptable guard (adversarial finding 1):** the
   approval transaction creates the project row in a state the legacy
   authentication paths reject — `_resolve_project_for_publication` and
   finalize's re-authentication
   ([`services.py:146–157,513–520`](../doc_hosting/registry/services.py))
   return a distinct 403 ("this root was approved through the registration
   flow; publishing opens at the credential cutover") instead of adopting or
   setting a secret on it. Mechanism (engineering option settled at review):
   an explicit approved-unadoptable state marker (e.g., a flag column) vs. a
   non-empty unusable `secret_hash` sentinel — both must satisfy the
   acceptance below; without the guard, the adoption branch would let any
   bearer-token holder claim a newly approved root and set their own secret
   on it before its approved maintainer publishes. The guard's removal lands
   with [08](08-minimal-publish-credential-cutover.md)'s cutover (the
   approval-boundary rejection subsumes it, and the legacy authentication
   paths it patches are deleted wholesale there).

## Non-goals

- **Any publish-path denial — except the bounded approved-row rejection
  of Scope item 5** (this plan's 06→08 takeover guard: approved rows are
  born unadoptable and rejected at both endpoints until 08's cutover) —
  every other publish-path denial
  ([08](08-minimal-publish-credential-cutover.md)'s cutover:
  pending/rejected/never-requested roots fail there; CI never creates
  roots there) is 08's, and this plan asserts no such behavior.
- The publish-credential cutover — [08](08-minimal-publish-credential-cutover.md).
- Authorization enforcement on other control-plane operations —
  [07](07-operation-authorization-enforcement.md).
- The identity model itself — [03](03-project-ownership-and-maintainer-model.md)
  (this plan creates memberships through it).
- Changing the shadow/nesting structural rules or the claim-lock machinery —
  consumed exactly as they exist.

## Proposed approach

Additive service functions in `registry/services.py` (project convention:
rules in services, enforced identically from the API adapters and
   [03](03-project-ownership-and-maintainer-model.md)'s authenticated
   maintainer-surface adapters):
`submit_registration_request`, `approve_registration_request`,
`reject_registration_request` — each audited with actor attribution; the
approval transaction creates the project row plus the first-maintainer
membership and evaluates the structural constraints and the claim lock
inside the same transaction. [03](03-project-ownership-and-maintainer-model.md)'s
authenticated maintainer surface gains the request/approval
surfaces as thin adapters. The publish path is touched **only** to add the approved-row rejection
(Scope item 5's guard — a distinct 403 for approved rows at both
endpoints); **for every pre-existing root nothing changes**: the legacy
claim route, the legacy pair, and the existing publish suite continue to
work unchanged beside the new machinery.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** D1, 03 — the approval rule this plan implements (as amended); the membership model the approval transaction creates through.
- Ordering note: prerequisites D1/03 complete first; this plan lands before
  [07](07-operation-authorization-enforcement.md)/[08](08-minimal-publish-credential-cutover.md),
  both of which build on its machinery. Its tests never publish through the
  new machinery; the legacy publish path is exercised **state-aware
  pre/post-08** (identical before and after this plan's own landing — its
  acceptance asserts exactly that), and the recorded run states which
  credential model applied. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).
- Coordination (soft): [39](39-legacy-registry-importer-stack-removal.md)
  shares the claim/services region (its claim-invariant states reference
  this plan's machinery); [32](32-postgresql-claim-concurrency-test-verification.md)
  exercises the approval-path concurrency proof under CI's PostgreSQL
  service (hard edge on this plan, recorded there);
  [08](08-minimal-publish-credential-cutover.md)'s denial semantics consume
  this plan's request records (hard edge, recorded there).

## Affected components

`doc_hosting/registry/models.py` (registration-request model),
`doc_hosting/registry/services.py` (request/approve/reject service functions;
the approval transaction reuses the existing structural checks and
`_acquire_claim_lock`), `doc_hosting/registry/admin.py` and [03](03-project-ownership-and-maintainer-model.md)'s
authenticated maintainer-surface adapters (request
submission, approval, and rejection adapters), `tests/unit/`.

## Data model change & development-reset expectation

Schema change: the registration-request record (path, optional domain,
repository intent, status pending/approved/rejected, reason, timestamps) and
its linkage to the approving staff actor and the created project/membership.
Additive on fresh state; no backfill proposed or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- **No guard is installed on any pre-existing route** — the approval
  machinery sits beside today's claim path without removing or gating any
  pre-existing behavior, so the security state after this plan is
  **identical to today's for every pre-existing root, plus the bounded
  approved-row unadoptable guard** (Scope item 5 — the one
  strictly-safer difference; new approved rows are born unadoptable and
  are publishable by nobody until 08's cutover). Nothing else is weakened;
  nothing else is falsely claimed.
- Fail closed on the approval action itself: only a staff (admin) identity
  may approve; an unauthenticated or non-staff approval is rejected with no
  project row or membership created (no partial state).
- Nested requests are staff-only; a non-staff nested request is rejected
  with no partial state, audited.
- Every mutation (submit/approve/reject) appends an `AuditEvent` with actor
  attribution; no secrets in payloads (existing `record_audit` convention).
- The advisory claim-lock serialization must not be weakened; the approval
  checks run inside it.

## Rollback

**Default (mandatory whenever any approved row survives): retain the
minimal guard.** Revert only the request/approval machinery commits,
**retaining the approved-row rejection and its negative tests**; every
surviving approved row remains unadoptable at **both endpoints in every
intermediate state**.

**A full revert (machinery + guard) is permitted only in this state:**
(i) the publish begin/finalize routes (or the service) are **stopped
first** (explicit operator action — no route serves a request); (ii) an
explicit, **audited** operator action **deletes only never-published
approved rows** — by construction every approved row in the pre-08 state
is never-published (the guard prevents publishing them), and **a row with
any completed publication forbids this path**; (iii) the machinery and
the guard are then reverted; (iv) **re-enable is gated on no adoptable
approved rows surviving** — none remain, so the reopened state is proven
**empty** of approved rows, never "proven protected by a removed guard's
tests". Routes are **never** re-enabled while any unprotected approved row
survives.

**Tests are evidence of the state, never the protection:** the protection
is the **retained minimal guard** or the **verified absence of approved
rows**; the manual development reset disposes of disposable data but is
**never the protection** (standing rule 1). Requests/approvals created
under the machinery are disposable under the same manual reset — never an
automatic deletion. If [08](08-minimal-publish-credential-cutover.md) has
already landed, 08's own rollback rules govern (the cutover replaced the
guard).

## Testing plan

**Ordering note (state-aware):** the legacy publish path behaves
**identically before and after this plan's landing** (that identity is this
plan's own acceptance); the existing publish tests run under whichever
credential model is live at execution — before
[08](08-minimal-publish-credential-cutover.md) the legacy pair, after it the
cutover pair — with the recorded run stating which applied. No coupled-landing mechanism of any kind exists (the [README](README.md)
ordering contract).

- Unit: an authenticated maintainer submits a registration request
  self-service (the "easily" acceptance for CORE-CONF-1's submission half);
  the request is stored pending and audited.
- Unit: a staff approval creates the project **and** the requester's
  first-maintainer membership in one audited transaction; the project
  exists and **serves nothing until published and enabled** (D2 rule 1).
- Unit: a non-staff approval is rejected (no project row, no membership, no
  partial state), audited; an unauthenticated request submission is
  rejected.
- Unit: a nested registration request (root beneath another project's
  root) by a non-staff identity is rejected; the same request by staff
  proceeds through the approval flow.
- Unit (request validation): a request whose root would shadow an existing
  project, nest conflictingly, or violate the structural constraints is
  **rejected at approval** with its reason recorded (CORE-CONF-1a's
  prevention evaluated at approval).
- Unit (PostgreSQL CI): two concurrent approvals for the same root —
  **exactly one succeeds**, no partial state (no duplicate project row, no
  partial membership), both outcomes audited.
- Unit (legacy-path inertness): the legacy publish path behaves
      identically before and after landing for every **pre-existing** root —
      the existing suite passes **unmodified** (including the legacy
      claim-by-first-publish tests, which keep passing untouched).
- Unit (**the approved-row unadoptable guard**): a publish to an approved
      root carrying the deployment bearer token and a new project secret is
      **rejected with a distinct 403** (begin and finalize alike, audited),
      and the approved project's row remains unadoptable — no secret is
      adopted or set, the unadoptable state is unchanged, and the root stays
      publishable by nobody until [08](08-minimal-publish-credential-cutover.md)'s
      cutover (after which the new pair and the approval boundary govern).
- `uv run pytest tests/unit` green; CI run with the PostgreSQL service for
  the approval-transaction concurrency paths.

## Acceptance criteria

- [ ] An authenticated maintainer submits a registration request
      self-service via [03](03-project-ownership-and-maintainer-model.md)'s
      authenticated maintainer surface (path, optional domain, repository
      intent); submission is audited with actor attribution.
- [ ] A staff approval creates the project and the requester's
      first-maintainer membership in one audited transaction; the project
      **serves nothing until published and enabled** (D2 rule 1).
- [ ] Non-staff approval is rejected fail-closed with no partial state and
      an audited rejection; nested registration by non-staff is rejected the
      same way.
- [ ] Concurrent approvals for the same root: exactly one succeeds
      (PostgreSQL CI), no duplicate project row, no partial membership, both
      outcomes audited.
- [ ] Request validation rejects shadow/nesting/structural conflicts **at
      approval** with the reason recorded (CORE-CONF-1a).
- [ ] Every mutation (submit/approve/reject) is audited with actor
      attribution.
- [ ] **Legacy-path inertness:** the legacy publish path behaves
      identically before and after this plan's landing for every
      pre-existing root — the existing suite passes unmodified; an
      unapproved path remains claimable exactly as today; **no
      approved-path enforcement is claimed** (that guarantee becomes true
      only at [08](08-minimal-publish-credential-cutover.md)).
- [ ] **The approved-row unadoptable guard:** a legacy publish (bearer
      token + new project secret) to an approved root is rejected with a
      distinct 403 at both endpoints, audited, leaving the row's unadoptable
      state intact (no secret adopted or set) — closing the 06→08 takeover
      window the adversarial review identified.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

D1's amended resolution (linked); CI run link including the PostgreSQL
concurrency run; audit samples (submission, approval, rejection with reason,
non-staff rejection); the inertness evidence (the unmodified existing suite
passing before/after).
