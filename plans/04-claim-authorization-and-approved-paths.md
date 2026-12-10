# Plan 04 — Claim authorization and approved paths

## Status

Proposed — not implemented. Aligned with
[D1](decisions/D1-approved-paths.md) (DECIDED — not implemented).

## Traceability

SC-1, RK-3, RC-1.

## Background & evidence

- SC-1: "the first holder of the global token can claim an unclaimed root with
  their chosen secret; there is no team/repository approval rule." Verified:
  the API's bearer gate
  ([`server.py:210–245`](../doc_hosting/server.py), `_require_publish_token`
  at `:135–144`) precedes
  `_resolve_project_for_publication`/`_claim_root`
  ([`services.py:123–158`](../doc_hosting/registry/services.py),
  `:202–241`), which enforce only shadow/nesting/foreign-ancestor rules —
  nothing restricts *which* roots may be claimed. The foreign-ancestor rule
  is possession-based today: a root nested under an existing project requires
  the **ancestor's** secret to match
  ([`services.py:222–231`](../doc_hosting/registry/services.py) — 403 when no
  ancestor accepts it).
- RC-1 asks to define "who may claim a root"; the assessment's open question
  is "approved paths" (OD-1 → D1).

## Decision gates

[D1](decisions/D1-approved-paths.md) — DECIDED — not implemented. Its
resolution re-anchors this plan's design (D1's own design-adjustment flag):
claims originate as **authenticated dashboard actions** by an account holding
the **staff-authorised creator privilege**, take **effect immediately** (the
privilege is the gate; there is no per-claim approval), and make the creator
the project's **first maintainer**. **CI never creates roots**: a publish to
an unclaimed root fails. D1's **nested-claims exception (user-confirmed
"Staff approve nested claims")**: **only deployment staff may claim roots
beneath another project's root** — a staff-only claim **action**, not a
request/approval queue — while authorised creators may still claim
**independent** roots immediately. Whether claim enforcement remains at
`_claim_root` or becomes a separate control-plane operation — and how the
existing bearer-first publish gate relates to the new claim surface — is
the design question D1 explicitly leaves to this plan's review; it is
**not** settled here. The existing shadow/nesting **structural** rules are
unchanged; the legacy **possession-based** ancestor authorization is
superseded by D1's exception — its removal is
[05](05-project-modification-authorization.md)'s cutover; its **replacement
rule** (staff-only nested claims) is this plan's Scope item 3.

## Goal & bounded outcome

Deliver D1's decided claim model: (1) a **dashboard claim** — an
authenticated control-plane action by an account holding the staff-authorised
creator privilege, taking effect immediately and making the creator the
project's first maintainer, audited with actor attribution; (2) the
**publish-path consequence** — a publish to an unclaimed root fails with a
distinct, actionable error and an audit event recording the rejection cause
(CI never creates roots); (3) the **nested-claim rule** — per D1's
exception, only deployment staff may claim roots beneath another project's
root; and (4) the **interim publish hold** (below) covering the
post-04/pre-05 interval. Bounded to *root claims only* — this plan is
explicitly **not sufficient for SC-6**: it does not restrict what an existing
project's publishers may do, nor staff/admin operations (that is
[03](03-project-ownership-and-maintainer-model.md)/[05](05-project-modification-authorization.md)).

**Interim publish hold (engineering deployment proposal of this plan set —
temporary availability, not new product semantics, and **not** a user-chosen
rollout mechanism: the user-approved changes are exactly D1/D3/D6's recorded
clauses):** a dashboard-created project carries **no**
legacy secret, and today's legacy gate authenticates *every* existing
project with `secret_hash` (`services.py:145–157`; finalize re-checks at
`:511–520`) — so after this plan lands and before
[05](05-project-modification-authorization.md)'s cutover, **no** project
(old or new) could publish safely, and the legacy adoption branch would let
a first bearer+caller-supplied-secret publish **set** an unowned secret
(contradicting the claim guard). The service is not deployed (greenfield —
no hot-compatibility is promised): this plan therefore **stops ALL
publishing (begin and finalize) fail-closed until 05's cutover restores
secured endpoints** — see Scope item 6. Dashboard claims keep working
(project + membership creation is unaffected); **already-published content
keeps serving unchanged** (the serving read path is untouched). The hold
ends **only** with 05's verified cutover (05's scope).

## Scope

1. **Claim surface (re-anchored per D1's design-adjustment flag):** a
   dashboard claim action gated on the staff-authorised creator privilege,
   creating the project and the creator's first maintainer membership (via
   [03](03-project-ownership-and-maintainer-model.md)'s model) in one audited
   motion. The claim path keeps the existing shadow/nesting structural rules
   and the PostgreSQL advisory claim lock serialization
   (`_acquire_claim_lock`, [`services.py:107–121`](../doc_hosting/registry/services.py))
   under whichever enforcement mechanism the design review chooses
   (`_claim_root` predicate vs. separate control-plane operation — D1's open
   question, not pre-chosen here).
2. **Publish-path failure:** a publish to an unclaimed root **fails**,
   fail-closed (403-class per existing convention), distinct from shadow
   (409) and credential (403) errors, and never distinguishable to an
   *unauthenticated* caller (the bearer gate still runs first).
3. **Nested-claim rule (D1's user-confirmed exception — this plan owns the
   rule; [05](05-project-modification-authorization.md) owns the old
   possession-check removal):** a claim of a root **nested under an existing
   ancestor project** is a **staff-only claim action**: it requires **both**
   deployment **staff** status **and** the **staff-authorised creator
   privilege** (the base claim rule of item 1 applies to every claim — no
   admin bypass is approved) — explicit, audited, immediate (it is **not** a
   request/approval queue, and staff status never substitutes for the
   privilege). Authorised creators (privilege held, non-staff) may still
   claim **independent** roots immediately. No membership prerequisite, no
   approval workflow, and no new role is imposed: the rule uses only D6's
   existing staff distinction. **CI never claims:** no publish credential
   (bearer, binding CI secret) can create a root — the claim surface is
   dashboard-only. The structural half of today's foreign-ancestor rule
   (detect the nesting; reject without authorization) is preserved; the
   authorization half moves from ancestor-secret possession to
   staff-only action.
4. **Creator-privilege administration surface:** staff grant/revoke the
   privilege via an audited control with actor attribution (D1(c)); claiming
   confers no rights beyond creator-maintainership of the claimed project.
5. Audit: every claim, every publish-path rejection, every nested-claim
   outcome (staff success and non-staff rejection), and every privilege
   grant/revoke appends an `AuditEvent` with actor attribution.
6. **Interim publish hold (fail-closed by construction):** the publish
   begin/finalize path is **disabled unconditionally** from this plan's
   landing until [05](05-project-modification-authorization.md) restores it
   secured: every begin and every finalize — for an existing project **or**
   a new one, with legacy-valid credentials or without — receives a
   non-success fail-closed response (engineering-settled 403-class
   `ServiceError`; **no new status literals invented**). **Enforced in the
   service layer** (not merely the route): no direct-service call bypasses
   it. The guard is **durable across restart** and **cannot be lifted
   except by 05's verified cutover**; its mechanism is an engineering
   option (neither pre-chosen): (a) a **persisted control-plane readiness
   guard** (a stored hold flag, lifted atomically by 05's cutover
   transaction), or (b) a **release-hard guard** (this deploy's begin/
   finalize code returns non-success unconditionally; the 05 deploy's code
   restores the secured endpoints — the hold then never exists as mutable
   state). The legacy secret-adoption branch **never fires** in this state
   (source immutability: no publish path executes). Already-published
   content keeps serving unchanged.

## Non-goals

- Authorization of operations on *existing* projects — [05](05-project-modification-authorization.md).
- The identity model itself — [03](03-project-ownership-and-maintainer-model.md).
- The publish-credential cutover (bearer + repository-scoped CI secret
  replacing the legacy per-project secret at both publish endpoints) and the
  **removal** of the old secret machinery (including today's
  possession-based ancestor check at `services.py:222–234` and the adoption
  branch at `:149–157`) — [05](05-project-modification-authorization.md)'s
  scope; this plan owns the *replacement rule*, 05 owns the removal.
- Changing the shadow/nesting structural rules.
- Any publish-path claim flow: after this plan lands there is none (CI never
  creates roots).

## Proposed approach

Build the dashboard claim as a service function in `registry/services.py`
(thin dashboard adapter, per project conventions) that creates the project
and the creator's maintainer membership in one audited transaction,
evaluating the Scope-item-3 staff-only check on the nested path; the
publish-path rejection rides the existing
`_resolve_project_for_publication`/`_claim_root` boundary's serialization.
The exact enforcement point is D1's open mechanism question, settled at this
plan's design review. The **interim publish hold** (Scope item 6) is
enforced at the head of the publish service path (`begin_upload`/
`finalize_upload` in `registry/services.py`), so route and direct-service
calls fail closed identically. Coordination with
[26](26-legacy-registry-importer-removal.md): both touch the claim region —
26 removes the legacy secret-adoption branch in
`_resolve_project_for_publication` (`:149–157`); land in either order and
rebase the other, keeping whichever claim invariant applies at that state —
today: an unclaimed-root claim requires the deployment bearer token plus a
new project secret; after this plan lands: claims originate only in the
dashboard and a publish to an unclaimed root fails (D1) — and **all**
publishing is held until [05](05-project-modification-authorization.md)'s
cutover (the adoption branch never fires in either case).

## Dependencies & coordination

- Hard dependencies: [D1](decisions/D1-approved-paths.md), [03](03-project-ownership-and-maintainer-model.md)
  — D1 resolved option 3 (claims gated on the ownership/maintainer model), so
  the 03 edge is **unconditional**: the claim creates the creator's first
  maintainer membership through 03's model. **No other hard edges:** the
  release sequencing of this plan and
  [05](05-project-modification-authorization.md) is the deployment-group
  operational constraint (see the [README](README.md) rollout contract),
  not additional DAG edges — nothing outside `{04, 05}` depends on this
  plan, and independently atomic plans (e.g. `27`, `24`) are never gates
  for it.
- Coordination (soft): [26](26-legacy-registry-importer-removal.md) (same
  claim/services region — state-dependent invariant, recorded there);
  [05](05-project-modification-authorization.md) (consistent error
  semantics; **05 hard-depends on this plan**: its credential cutover lands
  only after this plan's dashboard-only-claim model, so deleting the
  publish-path claim/credential machinery never reopens a claim or ancestor
  boundary — the two deploy as **one coupled release**, separately
  reviewed, with the hold lifting only at 05's verified cutover).

## Affected components

`doc_hosting/registry/services.py` (`_claim_root`, possibly
`_resolve_project_for_publication` call path; the staff-only nested-claim
check), `doc_hosting/registry/admin.py`/dashboard (claim + creator-privilege
adapters), `doc_hosting/server.py` (no change — `ServiceError` mapping
already generic, `server.py:242–245`), `tests/unit/`.

## Data model change & development-reset expectation

Schema-bearing via [03](03-project-ownership-and-maintainer-model.md)'s
membership linkage: the claim creates the creator's first-maintainer
membership through 03's model, and the **creator-privilege** flag storage
rides 03's account schema. The **persisted readiness-guard** variant of the
interim hold (Scope item 6, option (a)) would add a stored hold flag — a
greenfield schema change like any other here; the release-hard variant
(option (b)) adds none. Fresh state; no backfill is proposed or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Fail closed: enforcement rejects by default; an unavailable/ambiguous
  privilege state must reject the claim, never allow it; a nested-root claim
  by a non-staff actor rejects the same way.
- The advisory-claim-lock serialization must not be weakened; the new checks
  run inside it.
- Rejection responses must not leak privilege/holding details (error detail
  names the rule violated, not who holds the privilege).
- Audit rejections without recording secrets.
- **CI never creates roots:** no publish credential has any claim
  capability; the dashboard claim requires an individual local account
  (D6(b): no shared or role logins for mutations); the nested claim is
  staff-only per D1's exception.
- **The interim hold is fail-closed by default:** it rejects every publish
  (existing or new project, legacy-valid credentials or not) for the whole
  interval; it survives restarts; it has no toggle usable by callers;
  already-published content serves unchanged. The hold is a **temporary
  availability control** (technical deployment plan), not new product
  semantics: it exists only because the service is not deployed.

## Rollback

Per standing rule 1 (fail-closed rollback — see [README](README.md)): this
plan installs a **claim guard**, so a bare revert is prohibited once this
plan has landed — reverting would restore **CI/publish-path root claiming**
(D1 forbids it) while the publish routes remain available. A data reset
**cannot** be the protection: resetting the development database does not
remove a reverted open-claim route from the API. **No rollback of this plan
ever restores legacy publishing as evidence or as an end state** — the
claims guards (the dashboard-claim gate, the publish-path rejection, the
staff-only nested-claim rule) and the hold are preserved, never traded for
the legacy path. The rollback is exactly one of:

- **(a) retain the guards:** revert only non-guard commits (e.g. a defective
  privilege-admin surface), keeping the dashboard-claim gate, the
  publish-path rejection, the staff-only nested-claim rule, the hold, and
  their negative tests in place; or
- **(b) stop the affected mutation routes first, and keep them stopped until
  the secure readiness:** an explicit operator action disables the publish
  begin/finalize routes and the claim-mutation surface (or stops the
  service); then revert the defective commits; then **prove** with this
  plan's negative tests that a publish to an unclaimed root still fails, a
  creator-privilege-less dashboard claim still fails, and a non-staff
  nested claim still fails. **The mutation routes are never re-enabled onto
  the legacy publishing path** — they stay stopped until
  [05](05-project-modification-authorization.md)'s verified cutover
  provides the secure readiness (both endpoints enforcing the new pair).
  **Serving is unaffected throughout** (the read path is untouched), and
  **no publish-positive assertion is made in the window** — the evidence is
  negative-only.

The negative tests are the **evidence** the old path stayed closed, never
the protection itself. Where dependent plans
([03](03-project-ownership-and-maintainer-model.md)/
[05](05-project-modification-authorization.md)/
[26](26-legacy-registry-importer-removal.md)/
[12](12-branch-tag-version-mapping.md)/
[13](13-publish-triggers-on-merge-and-tag.md)) have also landed, the rollback
review demonstrates the same negative cases against the combined state.
Partial rollback states never widen access. **The interim hold is part of
this plan's guard set:** reverting this plan removes the hold *and* the
claim guard (restoring legacy publish-path claims) — so the hold's
persistence mechanism must be reverted in the same guarded sequence (routes
stopped first, never re-enabled onto the legacy path), and
the planned way the hold *ends* is only ever
[05](05-project-modification-authorization.md)'s verified cutover.
**Group unwind order:** where 05 has already landed, the release group
unwinds in reverse — 05's rule-1 rollback sequence completes before this
plan's begins; a mid-group rollback of this plan alone (05 not yet landed)
is the rule-1 sequence above.

## Testing plan

**Rollout execution: group-window isolated.** Inside the deployment window
only the **isolated, hold-focused tests below** run — **no full-suite pass
is required or claimed at this intermediate state** (the window is a
deliberate deployment phase, not a supported test configuration; see the
[README](README.md) rollout contract). **Standalone acceptance =
draft-verified unit guard + joint-release evidence with
[05](05-project-modification-authorization.md):** this plan is **never
marked complete** until the joint `04+05` release evidence exists (05's
group-final suite below). The complete existing integration suite — the
full suite as it exists at group-final: `tests/unit` plus the integration
suite after `05`'s own new-pair migration of its legacy-credential fixtures —
runs at group-final 05 with the valid new pair — not here.

**Hold-aware handling of the existing publish-positive suite and shared
fixtures** (e.g. `tests/unit/conftest.py:217–255`, `test_uploads.py`,
`test_serving.py` publish-success paths — assigned here for the window,
restored at 05): a **deployment-phase fixture switch** (engineering option,
settled at review) parameterizes the affected tests by deployed code phase.
**Fixture setup for publish-positive cases completes in the pre-hold
deployed phase** (the switch first deploys the pre-hold endpoints, the
fixture publishes, then the switch deploys the hold phase): **no successful
publication is attempted or needed in the hold phase** — in the hold phase
the tests assert the **fail-closed** behavior (every publish attempt is
rejected) and serving-unchanged over the pre-hold-published content, and in
the cutover phase they assert success with the valid new pair. The switch
selects the deployed code phase at the **endpoints** only: it never routes
a caller around the guard (no test-only bypass), and
no success assertion is silently dropped — every switched test's two
phase-assertions are recorded. **Legacy-credential positive tests are
removed/replaced at [05](05-project-modification-authorization.md)'s
cutover** with mapped new-pair equivalents (the final suite retains
equivalent coverage, recorded per test). **No blanket skip/xfail hides a
regression** in any state.

Isolated, hold-focused tests (the only tests executable in the window —
none publishes successfully):

- Unit: a dashboard claim by an account without the creator privilege is
  rejected with the defined error and audited; a claim by a privileged
  account succeeds, takes effect immediately, makes the creator first
  maintainer, and is audited with actor attribution (shadow/nesting
  structural rules still apply).
- Unit: a publish to an unclaimed root fails (CI never creates roots).
- Unit (**interim hold**): with the hold active, **every** begin and
  **every** finalize is blocked — on an **existing** project with
  **legacy-valid credentials** (bearer + correct legacy secret), on a **new**
  dashboard-claimed project, and without credentials — fail-closed,
  non-success, at the service layer (a direct service call is blocked
  identically); the legacy adoption branch **never fires** (no secret is
  adopted or set); a **restart maintains the hold** (durable guard);
  already-published content serves unchanged throughout.
- Unit (**staff-only nested claims — intersection**): a claim of a root
  nested under an existing ancestor project by an account holding **both
  staff status and the creator privilege** succeeds, takes effect
  immediately, and is audited; the same claim by a **staff account lacking
  the creator privilege** is **rejected** (staff status never substitutes);
  the same claim by a **privileged non-staff creator** is **rejected**
  (privilege never substitutes); both rejections are audited with no project
  row or membership created. **Independent** roots remain claimable
  immediately by any privileged (non-staff) creator.
- Unit (**CI-claim prohibition**): no publish credential combination (bearer
  token, any binding's CI secret) can create a root — the claim surface
  exists only on the authenticated dashboard path.
- Unit: the publish-path rejection is indistinguishable to callers without
  the bearer token.
- Unit (PostgreSQL CI): concurrent claims of the same root — exactly one
  succeeds, no partial state.
- **Runnable subset (named, replacing any full-suite claim):** exactly the
  isolated tests listed above plus the **unaffected non-publishing unit
  suite** (tests whose fixtures never attempt a successful begin/finalize),
  selected by a recorded `-k`/marker selector attached as evidence —
  `uv run pytest tests/unit -k "<recorded selector>"` green. **The full
  unit suite is not run in this state** — it runs at group-final
  [05](05-project-modification-authorization.md) with the valid new pair.

## Acceptance criteria

- [ ] A dashboard claim requires the staff-authorised creator privilege,
      takes effect immediately, and makes the creator the project's first
      maintainer — one audited transaction with actor attribution.
- [ ] A publish to an unclaimed root is rejected before any project row or
      storage write occurs; the rejection is audited with its cause (CI never
      creates roots).
- [ ] **The interim hold is total and durable:** every begin and every
      finalize — existing or new project, legacy-valid credentials or not,
      route or direct service call — is blocked fail-closed; the legacy
      adoption path never fires; a restart maintains the hold; current
      serving is never affected; the hold has no caller-usable toggle and
      ends only with [05](05-project-modification-authorization.md)'s
      verified cutover.
- [ ] A nested-root claim is a **staff-only action** requiring **both**
      staff status **and** the creator privilege: staff + privilege succeed
      immediately (audited); a staff account **lacking** the privilege and a
      privileged **non-staff** creator each fail closed with no partial
      state and an audited rejection. **No membership prerequisite, no
      approval queue, no new role, no admin bypass** (D1's exception,
      applied exactly); privileged non-staff creators claim **independent**
      roots immediately.
- [ ] No publish credential (bearer, binding CI secret) can create a root.
- [ ] Staff grant and revoke the creator privilege through an audited
      control.
- [ ] Existing nested-root and shadow *structural* behaviors are unchanged
      (existing structural tests pass unmodified).
- [ ] The claim-invariant coordination with
      [26](26-legacy-registry-importer-removal.md) is documented for **both**
      landing orders (26's acceptance mirrors it state-dependently): neither
      ordering reintroduces CI/publish-path root claiming after D1.
- [ ] **The isolated hold-focused suite passes** in the window; **no
      full-suite pass is claimed at the intermediate state**; the existing
      publish-positive tests are hold-aware per the deployment-phase fixture
      switch (fail-closed assertions recorded, no caller bypass, no blanket
      skip/xfail); **this plan is marked complete only with the joint
      `04+05` release evidence** (05's group-final suite, where the complete
      existing integration suite — the full suite as it exists at
      group-final: `tests/unit` plus the integration suite after `05`'s
      new-pair migration of its legacy-credential fixtures — passes with the
      valid new pair).

## Validation evidence to attach on execution

D1's resolution (linked — including the user-confirmed nested-claims
exception); CI run link; the claim-enforcement mechanism decision record
(D1's open flag, settled at design review); audit samples of a granted
privilege, a dashboard claim, a rejected non-staff nested claim, and a
rejected unclaimed-root publish.
