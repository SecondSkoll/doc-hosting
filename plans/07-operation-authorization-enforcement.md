# Plan 07 — Operation-authorization enforcement

## Status

Proposed — not implemented. Aligned with
[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)
(DECIDED — not implemented, amended per the updated-requirements precedence —
revision pending owner approval).

**Plan type:** Engineering. **Lineage:** supersedes the
authorization-enforcement scope of old plan 05 (split in the
updated-requirements replan; the publish-credential cutover scope of old 05
lands in [08](08-minimal-publish-credential-cutover.md)).

## Traceability

**Requirements (updated):** CORE-AC-1/2 (the enforcement half), CORE-SEC-2/4,
CORE-CONF-3/5/7/13 (the operation table rows), CORE-REL-5 (audit
attribution per mutation); supports CORE-CONF-13b (the layout-change
row), CORE-SEC-3 (the staff-only rows), HV-FUNC-3a (the banner
off-switch row), HV-CONF-2 (the path-migration row).

**Register:** A13 (the requirement-conforming tier table), A12 (redirect row).
**Legacy IDs:** SC-6 (enforcement half), RK-3, RC-1 — historical
cross-reference only (the old assessment basis is a deleted working-tree
file; state at git `133a78f`).

## Background & evidence

- SC-6: "Limit control to relevant contributors; add teams and individuals
  as maintainers" — the enforcement gap: today every checked operation is
  gated only by the two publish credentials or staff status; "Staff access
  and possession of a shared secret are not individual or team
  authorization."
- Project convention (verified): all business rules live in
  `registry/services.py`, enforced identically from API and admin —
  `server.py` handlers and `registry/admin.py` are thin adapters
  ([`services.py:1–42`](../doc_hosting/registry/services.py) module contract;
  every admin mutation calls services).
- The checked operations and their current enforcement points (verified):

  | Operation | Enforcement point (verified) |
  |---|---|
  | Secret rotation (legacy) | `ProjectAdmin.save_model` via [`admin.py:119–140`](../doc_hosting/registry/admin.py) — **removed by [08](08-minimal-publish-credential-cutover.md)'s cutover** |
  | **Project deletion** | `ProjectAdmin.delete_model` ([`admin.py:130–133`](../doc_hosting/registry/admin.py); audits `project.deleted`) |
  | **Publication deletion** | `PublicationAdmin.delete_with_audit` / `delete_model` ([`admin.py:178–205`](../doc_hosting/registry/admin.py); audits `publication.deleted`; `delete_selected` is popped from actions at `:174–177`) |
  | **Project domain change** | admin path: `ProjectAdminForm` field (`admin.py:65`); publish path: `_apply_publication_domain` ([`services.py:179–183`](../doc_hosting/registry/services.py)) rewrites `domain` on every publishing finalize |
  | Project settings / layout changes | `toggle_project_layout` ([`services.py:1133–1229`](../doc_hosting/registry/services.py)); `LayoutChangeAdmin` ([`admin.py:433–541`](../doc_hosting/registry/admin.py)) |
  | Path migrations | `create_root_migration` (`:1694–1738`) / `run_root_migration` (`:1769–1906`) via `PathMigrationAdmin` ([`admin.py:319–399`](../doc_hosting/registry/admin.py)) |
  | Redirect create / update / delete | `create_redirect` (`:857–892`), `update_redirect` (`:895–917`), `delete_redirect` (`:920–931`) via `RedirectAdmin` ([`admin.py:254–305`](../doc_hosting/registry/admin.py)) |
| Version enable / disable | the `enabled` toggle landed via [01](01-serving-publication-gating-and-version-enablement.md) — this plan's tier-table row governs who may toggle it (adversarial finding 3) |
  | Membership grant/revoke, team roster mutation | the service functions landed via [03](03-project-ownership-and-maintainer-model.md) |
  | Authorised-repository bindings and repo-scoped CI credentials (incl. rotation) | the stores landed via [05](05-branch-tag-version-mapping.md) |
  | Replacement-source approvals (D6 ③) | this plan's approval action; its route-integration is [08](08-minimal-publish-credential-cutover.md)'s |
  | Registration approval | [06](06-project-registration-and-approval-flow.md)'s staff-only approval action |

## Decision gates

[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md) —
DECIDED — not implemented, **amended per the updated-requirements precedence**
(revision pending owner approval). Its amended clause (c) fixes the tier
assignments this plan enforces (the table below). D6's deferred
operation→tier question (the old set's open actor dimension, A13) is
resolved requirement-conforming: the updated requirements' "A maintainer
can …" rows are mandatory outcomes (M8), so the table's project-scoped
mutations are **maintainers of the project + staff** — not a design-review
deferral. The **destructive rows** (project deletion, publication deletion,
domain change) are recorded in the table as **design gates** (proposed
values the owner may adjust; see the table).

## Goal & bounded outcome

Enforce, on the enumerated control-plane operations above, the
**requirement-conforming tier table** below — fail-closed, with per-mutation
audit attribution of the acting identity. For each listed operation, an
unauthorized identity receives a fail-closed rejection and an authorized one
succeeds with attribution. **The publish endpoints and credentials are
untouched:** publish authentication stays the legacy pair until
[08](08-minimal-publish-credential-cutover.md)'s cutover — this plan changes
no publish-credential behavior, and the existing publish tests pass
unmodified.

**Requirement-conforming tier table (M8; D6(c) as amended — fixed policy
except where a row is marked as a design gate):**

| Mutation category | Authorized identities |
|---|---|
| Membership grant/revoke (individuals/teams) | Maintainers of the project; staff retain global admin/recovery override (supersedes the earlier staff-only posture) |
| Team roster mutation | Any team member (indirect delegation confirmed intentional) |
| Authorised-repository bindings and repo-scoped CI credentials (incl. rotation) | Maintainers and staff |
| Replacement-source approvals (D6 ③) | Maintainers and staff |
| Registration approval ([D1](decisions/D1-approved-paths.md) as amended) | Staff only |
| **Version enable/disable** ([01](01-serving-publication-gating-and-version-enablement.md)'s toggle — CORE-CONF-5's core mutation) | Maintainers of the project + staff; the sole non-human actor is [16](16-superseded-version-auto-disable.md)'s approved-stream automation (D2 rule 3) — the recorded system-actor exception |
| Redirect create/update/delete | Maintainers of the project + staff |
| `default`-pin set/clear; `stable`/`latest` marker set/reassign/clear | Maintainers of the project + staff |
| Alias add/delete | Maintainers of the project + staff |
| Mapping-rule CRUD; source-ref allow-rule CRUD; regex-rule CRUD | Maintainers of the project + staff |
| Layout change; path migration | Maintainers of the project + staff |
| Banner off switch | Maintainers of the project + staff |
| Retry/refresh actions ([20](20-maintainer-refresh-retry-surface.md)) | Maintainers of the project + staff |
| Automation settings (the [16](16-superseded-version-auto-disable.md) retirement setting; the [15](15-regex-branch-tag-discovery.md)/[16](16-superseded-version-auto-disable.md) automation-approval consent setting) | Maintainers of the project + staff |
| **Project deletion** | **Design gate (proposed: staff only** — the destructive class; the owner may adjust**)** |
| **Publication deletion** | **Design gate (proposed: staff only** — the destructive class; the owner may adjust**)** |
| **Project domain change** | **Design gate (proposed: staff only** — externally visible routing; the owner may adjust**)** |
| **Legacy secret rotation** | **Staff only (current behavior, preserved until [08](08-minimal-publish-credential-cutover.md) removes the surface entirely)** |

All are audited with actor attribution; the audit *categories* are fixed by
D6(c) as amended and the event names are [03](03-project-ownership-and-maintainer-model.md)'s
deferred detail.

**Standing rule (completeness guarantee):** every *new* project-scoped
mutation introduced by another plan joins this table — and its tier
enforcement — at the moment that plan lands: each mutation-owning plan
enforces its decided tier inside its own service function (project
convention; fail-closed when identity or membership cannot be resolved) as
part of its own landing, and the row is recorded here so no project-scoped
mutation ever exists outside the table. Mutations that land before this
plan ([04](04-versioning-schema-and-ordering.md)'s alias add/delete,
[05](05-branch-tag-version-mapping.md)'s mapping/allow-rule and
binding/credential CRUD) **enforce their own maintainers-of-the-project
tiers inside their own service functions at their own landings** (each
hard-depends on 03's membership model — the tier check is inseparable
from the mutation, and each mutation's row joins this table at its own
landing); mutations that land after ([09](09-default-version-marker-redirects-and-root-redirect.md)'s
pins/markers, [12](12-non-default-version-banner.md)'s banner switch,
[15](15-regex-branch-tag-discovery.md)'s regex CRUD, [16](16-superseded-version-auto-disable.md)'s
automation settings, [19](19-build-level-rollback-primitive.md)'s rollback
action, [20](20-maintainer-refresh-retry-surface.md)'s retry/refresh actions)
join at their own landings. This plan's acceptance covers the table as it
exists when each mutation lands; a mutation landing outside the table is a
violation of this plan.

## Scope

1. One authorization helper family in `registry/services.py`, consulted by
   each listed service function (never in the adapters, preserving the
   single-rule-location convention), returning the acting identity for the
   audit payload; an unresolvable or ambiguous identity rejects fail-closed.
2. Per-operation enforcement wiring for every row in the table above that
   exists in code at this plan's landing (the pre-existing operations), with
   per-mutation audit attribution.
3. The replacement-source **approval action** (D6 ③): a control-plane action
   by maintainers/staff that records the approval with attribution —
   inert until [08](08-minimal-publish-credential-cutover.md)'s
   route-integration makes the ③ prevention-and-flag flow consume it
   (08 owns the route integration and the provenance-update wiring; this
   plan owns the action's authorization tier and audit).
4. The standing rule above (the table is the maintained inventory; each
   later plan's new mutation joins it at its own landing with its tier
   enforcement in its own service function).

## Non-goals

- The identity model/schema — [03](03-project-ownership-and-maintainer-model.md).
- The registration/approval machinery — [06](06-project-registration-and-approval-flow.md)
  (this plan enforces its staff-only approval tier; the flow itself is 06's).
- **The publish-credential cutover** — [08](08-minimal-publish-credential-cutover.md)'s
  (endpoint pair enforcement, legacy-secret removal, publisher/workflow
  retargeting, the ①②③ route-integration, the fixture migration, and the
  credential-documentation cutover all land there). This plan touches no
  publish endpoint and no publish credential.
- The version enable/disable toggle's *semantics* — [01](01-serving-publication-gating-and-version-enablement.md)'s
  (this plan adds only its tier row).

## Proposed approach

One authorization helper in `registry/services.py` consulted by each listed
service function (never in the adapters, preserving the single-rule-location
convention), returning the acting identity for the audit payload; rejections
raise `ServiceError` with distinct status/detail so adapters need no changes
(the existing `except services.ServiceError` mapping, e.g.
`server.py:242–245`, carries them). The tier table above is the maintained
inventory; each mutation's check runs inside its own service function —
fail-closed when the acting identity or its membership cannot be resolved
(no silent allow on error). API and admin adapters enforce identically
because both call the same service function.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** D6, 03 — the tier policy it enforces; the identity model and attribution payloads it enforces with.
- Ordering note: prerequisites D6/03 complete first; this plan lands before
  [08](08-minimal-publish-credential-cutover.md) (whose cutover consumes this
  plan's approval tiers and helper). Its tests never publish; the legacy
  publish path is exercised **state-aware pre/post-08** and is **unchanged
  by this plan** (its acceptance asserts exactly that), with the recorded
  run stating which credential model applied. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).
- Coordination (soft): [08](08-minimal-publish-credential-cutover.md)
  (consumes the ③ approval action and the enforcement helper at the publish
  routes — hard edge, recorded there), the mutation-owning plans
  ([04](04-versioning-schema-and-ordering.md)/[05](05-branch-tag-version-mapping.md)/[09](09-default-version-marker-redirects-and-root-redirect.md)/[12](12-non-default-version-banner.md)/[15](15-regex-branch-tag-discovery.md)/[16](16-superseded-version-auto-disable.md)/[19](19-build-level-rollback-primitive.md)/[20](20-maintainer-refresh-retry-surface.md))
  join their rows per the standing rule.

## Affected components

`doc_hosting/registry/services.py` (the authorization helper family; the
per-operation enforcement wiring for the pre-existing operations listed
above; the ③ approval action), `doc_hosting/registry/admin.py` (no new
surface of its own — adapters already thin and compliant) together with
[03](03-project-ownership-and-maintainer-model.md)'s authenticated
maintainer surface (the adapters this plan's tiers must also hold on — see
the acceptance), `doc_hosting/server.py` (no new surface — the publish
endpoints are untouched), `tests/unit/`.

## Data model change & development-reset expectation

Schema change: the ③ approval-action record (attribution + linkage) joins
the fresh-state control-plane schema; nothing else. Additive; no backfill
proposed or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Fail closed on every listed operation: unresolvable identity ⇒ reject,
  never allow; no membership row ⇒ reject, never implicit-allow.
- Attribution must survive concurrent mutations (no cross-request identity
  leakage); no secrets in payloads; constant-time comparisons where tokens
  are compared (the existing `secrets.compare_digest` convention,
  [`server.py:142`](../doc_hosting/server.py)).
- Immutable audit: attribution fields append with the event, never update it.
- Staff-only surfaces keep requiring staff (Django admin's built-in gate)
  *plus* the operation-level rule where the table says so.
- The destructive rows' design-gate values are proposals; adjusting a gate
  value changes only the recorded value and the tests that read it (see the
  [README](README.md) design-gate convention).

## Rollback

Per standing rule 1 (fail-closed rollback — see [README](README.md)): this
plan installs **authorization guards**, so a bare revert is prohibited once
landed — reverting would restore the pre-enforcement behavior (unauthorized
mutations accepted) while the mutation routes remain available. A data reset
**cannot** be the protection: it does not remove a reverted open route from
the API. The rollback is exactly one of: **(a) retain the guards** — revert
only non-guard commits (e.g. a defective adapter), keeping the
authorization checks, the ③ approval tier, and their negative tests in
place; or **(b) stop the affected mutation routes first** — an explicit
operator action disables the affected control-plane mutation surfaces (or
stops the service), then revert, then **prove** with this plan's
negative-test matrix that an unauthorized identity is still rejected on
every operation in the table, then re-enable. The negative tests are the
**evidence** the old paths stayed closed, never the protection itself.
Partial rollback states never widen access. The publish routes are
untouched by this plan and stay in whatever state
[08](08-minimal-publish-credential-cutover.md)'s own rollback rules govern.

## Testing plan

**Ordering note (state-aware):** these tests never publish; the legacy
publish path is asserted **unchanged** (the existing publish tests pass
unmodified — before and after this plan's landing, under whichever
credential model is live: pre-[08](08-minimal-publish-credential-cutover.md)
the legacy pair, post-08 the cutover pair; the recorded run states which
applied). No coupled-landing mechanism of any kind exists (the
[README](README.md) ordering contract).

- Unit, per operation in the table that exists in code at this plan's
  landing (including publication deletion, project deletion, and **the
  admin domain-change path**): an authorized identity succeeds with
  attribution in the audit payload; an unauthorized identity is rejected
  with the defined error and no mutation occurred (verify storage untouched
  where applicable — for deletions, the row still exists after rejection).
- Unit (**the publish-path domain rewrite — the permitted neutrality
  regression assertion**): the finalize-time domain rewrite
  ([`services.py:179–183`](../doc_hosting/registry/services.py)) is
  asserted **unchanged** by this plan (the existing publish tests,
  including `test_finalize_applies_the_session_domain`, pass
  unmodified). **No tier-enforcement test of the publish-path rewrite
  and no removal assertion exists in this plan** (the removal is
  [08](08-minimal-publish-credential-cutover.md)'s own 1:1 mapped test —
  07 neither enforces nor removes that path).
- Unit: admin and API paths enforce identically (same service function —
  assert via both adapters where both exist).
- Unit: staff-only rows (registration approval; the legacy secret rotation
  until [08](08-minimal-publish-credential-cutover.md) removes it) remain
  staff-gated; the design-gate destructive rows enforce their recorded
  proposed values exactly.
- Unit (standing rule): a mutation that landed outside this plan's
  pre-existing inventory — [04](04-versioning-schema-and-ordering.md)'s alias
  add/delete — has a corresponding table row and an enforcement test at
  this plan's landing; every mutation that later lands joins the table at
  its own landing (each later plan's own acceptance asserts its row).
- Unit (③ approval action): a maintainer/staff approval records with
  attribution; an unauthorized identity is rejected fail-closed with no
  approval recorded. (The approval's publish-path *effect* — the
  prevent-and-flag flow consuming it — is
  [08](08-minimal-publish-credential-cutover.md)'s route-integration
  acceptance, never this plan's.)
- Unit: the legacy publish path behaves identically before and after landing
  (existing publish tests pass unmodified — publish authentication stays
  the legacy pair).
- `uv run pytest tests/unit` green; PostgreSQL CI for the
  constraint-sensitive paths.

## Acceptance criteria

- [ ] Every operation in the table — including publication deletion,
      project deletion, and **domain changes via the admin path** (the
      design-gate row) — rejects an identity the tier table does not
      authorize for it, with no partial mutation (deletions leave rows
      intact). The **publish path's finalize-time domain rewrite**
      ([`services.py:179–183`](../doc_hosting/registry/services.py)) is
      legacy CI-driven behavior: it is *unchanged here* (this plan's
      publish-neutral criterion holds — the existing publish tests,
      including `test_finalize_applies_the_session_domain`, pass
      unmodified), and it is **removed at
      [08](08-minimal-publish-credential-cutover.md)'s cutover** (publishing
      no longer changes the domain; the domain is staff-set per the
      design-gate row, and the existing test is replaced 1:1 there) — a
      forward pointer recorded in both plans, never an assertion of this
      plan's landing.
- [ ] Every authorized mutation of a listed operation records the acting
      identity in its audit event.
- [ ] The staff admin and [03](03-project-ownership-and-maintainer-model.md)'s
      authenticated maintainer surface enforce identically (single rule
      location verified by tests exercising both adapters; the maintainer
      surface's own read-scoping — maintainers read only their own
      projects' records — is 03's acceptance, and this plan's table governs
      **mutations**; no cross-project mutation is possible from the
      maintainer surface).
- [ ] The requirement-conforming tier table is enforced exactly as recorded
      (M8 rows: maintainers of the project + staff; D6(c) rows per their
      clause; staff-only rows staff-gated; destructive rows at their
      recorded design-gate values) — **including the version enable/disable
      row**: a maintainer of the project (via
      [03](03-project-ownership-and-maintainer-model.md)'s authenticated
      surface) or a staff identity toggles successfully with attribution;
      a non-member identity is rejected fail-closed with no state change;
      automation toggles only through
      [16](16-superseded-version-auto-disable.md)'s approved-stream
      succession (the system-actor exception — an automation toggle outside
      succession is rejected, mirroring D2 rule 4).
- [ ] The standing rule is proven for one mutation that landed outside this
      plan's pre-existing inventory (alias add/delete: table row +
      enforcement test at this plan's landing), and the table is the
      maintained inventory for every later mutation.
- [ ] The ③ approval action enforces its maintainers+staff tier with
      attribution, fail-closed for unauthorized identities.
- [ ] **The publish endpoints and credentials are untouched:** publish
      authentication stays the legacy pair; the existing publish tests pass
      unmodified; no publish-credential behavior changed by this plan alone.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

D6's amended resolution (linked — including the extended clause (c)
categories); the finalized operation → tier table (including the destructive
rows' design-gate values as recorded); CI run link; audit samples per
operation class.
