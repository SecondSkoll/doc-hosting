# Plan 05 — Project modification authorization

## Status

Proposed — not implemented. Aligned with
[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)
(DECIDED — not implemented).

## Traceability

SC-6 (enforcement half), RK-3, RC-1. **Owner of the D6 publish-credential
cutover** (assigned in the plans-alignment update; recorded in D6's
Resolution).

## Background & evidence

- SC-6: "Limit control to relevant contributors; add teams and individuals as
  maintainers" — the enforcement gap: today every checked operation is gated
  only by the two publish credentials or staff status; "Staff access and
  possession of a shared secret are not individual or team authorization."
- Project convention (verified): all business rules live in
  `registry/services.py`, enforced identically from API and admin —
  `server.py` handlers and `registry/admin.py` are thin adapters
  ([`services.py:1–42`](../doc_hosting/registry/services.py) module contract;
  every admin mutation calls services).
- Current publish authentication (verified): both publish endpoints demand
  the deployment bearer token plus a per-project `project_secret` —
  begin at [`server.py:210–245`](../doc_hosting/server.py)
  (`_require_project_secret` at `:147–151`, called at `:225`) and finalize at
  `server.py:247–282` (called at `:264`). **Every use of the legacy secret
  (verified by source grep this session):** request body fields
  `server.py:66,73`; `_resolve_project_for_publication`
  ([`services.py:123–158`](../doc_hosting/registry/services.py)) —
  existing-project authentication via `check_secret` at `:147`, and the
  legacy secret-adoption branch at `:149–157`; `_claim_root`
  (`services.py:202–241`) — the **foreign-ancestor check** (a nested root
  requires the ancestor's secret — `candidate.secret_claimed and
  candidate.check_secret(...)` at `:225`, 403 at `:226–231`) and the
  fresh-claim `set_secret` at `:233–234`; `finalize_upload` — re-authentication
  `check_secret` 403 at `:512–514` and the defensive secret-set branch at
  `:515–520`; `ProjectAdmin` rotation — write-only form field
  ([`admin.py:54–68`](../doc_hosting/registry/admin.py)) and
  `save_model`/`set_secret` at `admin.py:119–140`; the storage machinery
  itself — `Project.secret_hash`
  ([`models.py:42`](../doc_hosting/registry/models.py)),
  `set_secret`/`check_secret` (`models.py:60–68`) and the `secret_claimed`
  property (`models.py:70–72`), plus the historical
  `migrations/0001_initial.py:22` field definition (regenerated on fresh
  state, never edited); the publisher's settings and both request bodies
  ([`scripts/publish.py:106–134,176–187,250–296`](../scripts/publish.py));
  the supplied workflow's env wiring
  ([`.github/workflows/publish-docs.yaml:41–50`](../.github/workflows/publish-docs.yaml)).

## Decision gates

[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md) —
DECIDED — not implemented; this plan consumes its resolution (and its model
half, [03](03-project-ownership-and-maintainer-model.md); the
authorised-repository binding and CI-credential store,
[12](12-branch-tag-version-mapping.md); and the dashboard-only claim model,
[04](04-claim-authorization-and-approved-paths.md) — all land first; hard
dependencies). D6(c) fixes the tier assignments for the mutation categories
it names (membership, team rosters, authorised-repository
bindings/credentials, replacement-source approvals, creator privilege); the
per-operation tier split for the **pre-existing** operations in the table
below remains a design-review output (D6's deferred operation→tier table) —
no split is pre-decided here for those rows. The formerly deferred
"project-secret rotation ownership" question is **subsumed** by D6's
user-confirmed credential model (the legacy per-project secret is replaced;
its removal is this plan's cutover below — greenfield work with no
migration/backfill obligation).

**Why this plan lands after 04 (hard edge) — and why the two deploy as one
coupled release:** the cutover deletes the
publish-path claim/credential machinery (`_claim_root`,
`_resolve_project_for_publication`'s secret checks). Landing it while begin
could still create roots through `_claim_root` would either break publishing
or reopen a claim/ancestor boundary. After 04, **CI never creates roots**:
no publish path needs the claim machinery at all. Per the
[README](README.md) rollout contract, 04 and this plan are the **release
group** — separately reviewable atomic plans, **one coupled deployment**:
04's guard commit deploys first inside the release, this plan's cutover
commit deploys second; the group's legitimate joint prerequisites (`01, 02,
03, 08, 12` via the semantic edges — `12` is the cutover-group prerequisite
explicit in this plan's hard dependencies) complete first; **nothing else
gates the group** (independently atomic plans such as `27`/`24` are never
cutover gates); and the group claims **no intermediate production
state** (the service is not deployed). The post-04/pre-05
window is covered by 04's **interim publish hold** (all publishing
fail-closed — an engineering deployment proposal of this plan set, never
new product semantics, and never a user-chosen rollout mechanism): **this plan's cutover lifts the hold atomically with its own
landing** — the secured endpoints (both), the removal inventory, the
publisher retargeting, and the workflow checks land in **one commit**, so
the hold never ends into an unsecured state and there is no partial lift
(one endpoint accepting the pair while the other still holds is
impossible).

## Goal & bounded outcome

Two bounded, observable outcomes:

1. **Operation authorization:** enforce, on the enumerated control-plane
   operations below, which operations require a project maintainer (per D6's
   policy) versus staff, with per-mutation audit attribution of the acting
   identity. For each listed operation, an unauthorized identity receives a
   fail-closed rejection and an authorized one succeeds with attribution.
2. **Publish-credential cutover (D6's user-confirmed model, owned here):**
   **both** publish endpoints — begin (`server.py:210–245`) and finalize
   (`server.py:247–282`) — authenticate **exactly** the pair: the
   deployment bearer token **(kept)** plus the **repository-scoped CI
   secret** of the authorised-repository binding the publish attests to.
   The legacy per-project `project_secret` is **rejected as authentication
   at both endpoints** (it is replaced, **not** retained as a third
   credential), and **every** use of its machinery — the authentication
   checks **and** the authorization checks (existing-project secret match;
   nested-root ancestor-secret match) — is removed or replaced per the
   inventory below (greenfield: no migration/backfill). Publishing then
   carries D6(b)'s self-reported attestation recorded as **claims, not
   cryptographic proof**, with the prevent-and-flag conditions enforced
   below.

## Scope

The checked operations, enumerated per the conventions (all rules in
`registry/services.py`, adapters call them) — a **complete inventory of
project-scoped mutations**, including the destructive ones:

| Operation | Enforcement point (verified) |
|---|---|
| Publish begin | `begin_upload` via `server.py:210–245`; claim/auth in `services.py:123–158`, `:202–241` |
| Publish finalize | `finalize_upload` via `server.py:247–282`; `services.py:477–574` |
| Secret rotation | `ProjectAdmin.save_model` via [`admin.py:119–140`](../doc_hosting/registry/admin.py) — **removed by the cutover below** |
| **Project deletion** | `ProjectAdmin.delete_model` ([`admin.py:130–133`](../doc_hosting/registry/admin.py); audits `project.deleted`) |
| **Publication deletion** | `PublicationAdmin.delete_with_audit` / `delete_model` ([`admin.py:178–205`](../doc_hosting/registry/admin.py); audits `publication.deleted`; `delete_selected` is popped from actions at `:174–177`) |
| **Project domain change** | admin path: `ProjectAdminForm` field (`admin.py:65`); publish path: `_apply_publication_domain` ([`services.py:179–183`](../doc_hosting/registry/services.py)) rewrites `domain` on every publishing finalize |
| Project settings / layout changes | `toggle_project_layout` ([`services.py:1133–1229`](../doc_hosting/registry/services.py)); `LayoutChangeAdmin` ([`admin.py:433–541`](../doc_hosting/registry/admin.py)) |
| Path migrations | `create_root_migration` (`:1694–1738`) / `run_root_migration` (`:1769–1906`) via `PathMigrationAdmin` ([`admin.py:319–399`](../doc_hosting/registry/admin.py)) |
| Redirect create / update / delete | `create_redirect` (`:857–892`), `update_redirect` (`:895–917`), `delete_redirect` (`:920–931`) via `RedirectAdmin` ([`admin.py:254–305`](../doc_hosting/registry/admin.py)) |
| Version enable / disable | the `enabled` toggle landed via [01](01-serving-publication-gating-and-version-enablement.md) |

**Standing rule (completeness guarantee):** every *new* project-scoped
mutation introduced by a later plan joins this table — and its enforcement —
at the moment that plan lands: [06](06-default-version-and-root-redirect.md)'s
default-pin set/clear **and D3 marker (`stable`) set/reassign/clear**,
[10](10-non-default-version-banner.md)'s banner
off switch, [12](12-branch-tag-version-mapping.md)'s mapping rule CRUD,
**source-ref allow-rule CRUD, authorised-repository binding and repo-scoped
CI credential CRUD/rotation**, and [14](14-regex-branch-tag-discovery.md)'s
regex rule CRUD, **plus D2 alias add/delete ([08](08-versioning-schema-and-ordering.md))
and D6's replacement-source approvals**. This plan's
acceptance covers the table as it exists when each mutation lands; a mutation
landing outside the table is a violation of this plan.

**Decided tier assignments (D6(c), fixed policy — not proposals):**

| Mutation category | Authorized identities |
|---|---|
| Membership grant/revoke (individuals/teams) | Maintainers of the project; staff retain global admin/recovery override (supersedes the earlier staff-only posture) |
| Team roster mutation | Any team member (indirect delegation confirmed intentional) |
| Authorised-repository bindings and repo-scoped CI credentials (incl. rotation) | Maintainers and staff |
| Replacement-source approvals | Maintainers and staff |
| Creator privilege ([D1](decisions/D1-approved-paths.md)) | Staff only |

All are audited with actor attribution; the audit *categories* are fixed by
D6(c) and the event names are [03](03-project-ownership-and-maintainer-model.md)'s
deferred detail.

**Publish-credential cutover (this plan owns; D6's user-confirmed model) —
every legacy-secret use, verified against source:**

1. **Endpoint authentication (both, verified surfaces):** begin
   (`server.py:210–245`) and finalize (`server.py:247–282`) each authenticate
   (a) the deployment bearer token (unchanged — `_require_publish_token`,
   `server.py:135–144`) **and** (b) the **repository-scoped CI secret** of
   the authorised-repository binding named by the publish's attestation
   (bound per [12](12-branch-tag-version-mapping.md)'s store; compared
   constant-time against the binding's stored hash; never logged). **Both**
   endpoints enforce the pair — the check is *verified behavior* of the
   cutover, not a descriptive note. This **replaces** the existing-project
   `check_secret` authentications at `_resolve_project_for_publication`
   (`services.py:147`) and `finalize_upload` (`services.py:512–514`).
2. **Legacy secret rejected:** `project_secret` is **not accepted** as
   authentication at either endpoint — a begin or finalize carrying only the
   legacy secret fails closed; the pair above is the **complete** credential
   set (no third credential).
3. **Authorization checks replaced:** the *existing-project* authorization
   (a publish must name a binding authorised for the project it publishes
   to — ① below) replaces the `check_secret` ownership proof; the
   **nested-root/foreign-ancestor** rule's replacement — a **staff-only
   claim action** (D1's user-confirmed "Staff approve nested claims"
   exception: only deployment staff may claim roots beneath another
   project's root; authorised creators may still claim independent roots
   immediately; **not** a request/approval queue) — is **owned by
   [04](04-claim-authorization-and-approved-paths.md)** (its Scope item 3)
   and consumed here: after 04, the publish path **never claims**, so
   `_claim_root`'s secret-based checks (`services.py:222–234`) are deleted
   outright with no interim open state. The structural shadow/nesting rules
   and the advisory claim-lock serialization are preserved.
4. **Complete removal inventory (verified by source grep this session —
   not just the endpoints/models):** the request-field requirement
   `_require_project_secret` (`server.py:147–151`), the `project_secret`
   body fields (`server.py:66,73`) and both call sites (`server.py:225`
   begin, `:264` finalize); the `_resolve_project_for_publication` secret
   checks (`services.py:147`) and its legacy adoption branch
   (`services.py:149–157` — coordination with
   [26](26-legacy-registry-importer-removal.md): whichever of 26 and this
   plan lands first removes it, the other rebases); the `_claim_root`
   secret-based checks and fresh-claim `set_secret`
   (`services.py:222–234`) — dead once 04 lands; the `finalize_upload`
   re-authentication and defensive branch (`services.py:512–520`,
   re-reviewed: with no secret-less project state reachable, keep-or-remove
   is recorded at execution); the admin write-only rotation field and its
   save path ([`admin.py:54–68,119–140`](../doc_hosting/registry/admin.py) —
   the table's "Secret rotation" row dies with them); the storage machinery
   (`models.py:42` `secret_hash`, `set_secret`/`check_secret`
   `models.py:60–68`, the `secret_claimed` property `models.py:70–72`);
   the historical    `migrations/0001_initial.py:22` field definition
   (**regenerated on fresh state, never edited**); the publisher's
   credential surface (item 6); **and the integration/deployment
   legacy-secret wiring (verified by source grep): the integration
   fixture's hard-coded `PROJECT_SECRET`
   ([`tests/integration/conftest.py:43,229`](../tests/integration/conftest.py))
   and the legacy 403/422 `project_secret` semantics asserted by
   `test_integration_publish_checks_both_credentials`
   ([`tests/integration/test_publish_flow.py:56–60,93–98,156–209`](../tests/integration/test_publish_flow.py)),
   migrated per Testing below, plus `scripts/deploy.py`'s `PROJECT_SECRET`
   generation and printed setup guidance
   ([`scripts/deploy.py:704–710,1060–1101`](../scripts/deploy.py)) — future
   execution-time changes recorded here as plan instruction only (no code
   changes now)**.
5. **Session credential-generation marker (engineering mechanism proposal —
   settled at review; never a stored secret; no policy invented):** every
   `UploadSession` records at begin the **credential generation** it was
   begun under (an opaque, non-secret stamp of the current
   credential-model generation; representation engineering-deferred).
   Finalize requires the session's recorded generation to **match the
   current one**: a session begun under the legacy credential (older or
   **missing** stamp) is **rejected with a distinct, actionable error —
   even when a newly valid bearer+binding pair is presented**; a session
   begun under the current generation with the valid pair finalizes
   normally. This is the explicit detection rule: an old-credential-begun
   session can never finalize under **either** an old secret **or** a newly
   valid pair — it fails closed, is **never deleted by the failed
   finalize**, performs **no mutation** of any source/version state (no
   publication row, no served-object membership, no provenance update),
   and remains pending until its existing expiry (`models.py:133`), its
   staged bytes falling to
   [02](02-atomic-publication-content-switch.md)'s guarded staging cleanup
   when that lands. **No historical migration/backfill:** the marker
   applies to new sessions; pre-cutover pending sessions are simply
   rejected (greenfield: the manual development reset discards them
   anyway). *Optional ownership detail (recorded at review, never a
   product decision):* binding-credential **revocation semantics** —
   rotating a binding's CI secret may invalidate sessions begun under the
   rotated generation, reusing the same marker comparison.
6. **Publisher AND supplied manual-workflow retargeting (same commit — the
   manual workflow is never left broken):** `scripts/publish.py` publishes
   with the **API token + the binding's CI secret** (settings/env and both
   request bodies — `scripts/publish.py:106–134,176–187,250–296`; exact
   field names are engineering-settled at review; the *pair* is D6's fixed
   policy). **The current dispatch-only workflow
   ([`.github/workflows/publish-docs.yaml`](../.github/workflows/publish-docs.yaml)
   — verified: `workflow_dispatch`-only, env at `:41–50`) is rewired in the
   same change** with a **fail-closed permitted-ref boundary from this
   plan's own landing** ([13](13-publish-triggers-on-merge-and-tag.md)'s
   gate specifics reused equivalently, mandated now — **no new product
   choice**):
   - The cutover pair lives in a **GitHub environment** whose **deployment
     protection rules permit exactly the currently-claimed publishing
     ref(s)** (the protected branch) — a **platform trust/policy
     mechanism** (GitHub environment deployment protection), **distinct
     from** [12](12-branch-tag-version-mapping.md)'s API-acceptance-side
     source-ref allow-rule: the environment gates **credential
     distribution by ref trust**; the allow-rule gates **source
     acceptance**; neither implies the other.
   - **Workflow inputs are controlled:** the dispatch inputs cannot steer
     credentials outside the permitted refs (a dispatch from a
     non-permitted ref simply receives no environment secrets).
   - **Negative tests at this plan's own landing (required, before the
     cutover is considered operational):** a `workflow_dispatch` from a
     **non-permitted ref** and a workflow file added on an **unprotected
     branch** (and any **fork** run) receive **neither** credential — run
     logs evidence zero secret availability.
   - **Never** a repository-secret-scope fallback; no other credential
     added.
   - **Triggers are unchanged** (still dispatch-only): automatic triggers
     and the full protected-ref *trigger* boundary are
     [13](13-publish-triggers-on-merge-and-tag.md)'s — 13 **extends** this
     already-established secret boundary to the automatic triggers; it
     never first-establishes it. An observable **manual-dispatch success
     test** under the new wiring is part of this plan's acceptance (with
     the enablement step of the Testing section); the interim state never
     contains an unscoped secret.
7. **Publish-path prevent-and-flag (D6(b), fixed policy):** publish
   begin/finalize additionally enforce — ① the self-reported repository ≠
   the stored authorised-repository binding **or the binding is not
   authorised for the published project**; ② the branch/tag is not allowed
   by the project's configured source-ref rules (optional,
   acceptance-only per D2(a) — [12](12-branch-tag-version-mapping.md)'s);
   ③ the publish replaces an existing version whose recorded source
   mismatches. ① and ② are **hard rejects**; ③ is overridable by a
   maintainer/staff approval, which updates the **approved publishing
   provenance while the version keeps its identity and URL**; a new commit
   from the *same* source is an ordinary replacement, never a conflict;
    approval **never** overrides ①②. The self-reported fields (repository,
    branch-or-tag, commit hash) are recorded **claims, not cryptographic
    proof** — no verified-identity mechanism is adopted.
8. **User-facing documentation cutover (this plan owns; same landing state as
   the endpoint cutover):** in the same bounded change, the credential
   instructions in the existing product documentation are replaced to describe
   exactly the landed pair — the deployment bearer token (kept) plus the
   authorised-repository binding's repository-scoped CI secret — with the
   legacy `project_secret` **rejected as authentication at both endpoints**
   and **no third credential** introduced. The **eleven** existing documents
   (anchors verified against the current runtime —
   [`server.py:225,264`](../doc_hosting/server.py) still demand the legacy
   pair; **no product documentation changes now**): the reference pages —
   [`docs/reference/http-api.rst`](../docs/reference/http-api.rst)
   (`:14–23,39–50,96–101,112,154–160` — auth endpoints, both-gate legacy
   rejection),
   [`docs/reference/configuration.rst`](../docs/reference/configuration.rst)
   (`:134–155` — publisher CLI, CI environment, deploy helper; `:15,77`
   stay — the bearer is kept),
   [`docs/reference/components.rst`](../docs/reference/components.rst)
   (`:62,104` — publisher CLI),
   [`docs/reference/use-cases.rst`](../docs/reference/use-cases.rst)
   (`:23–25,41,46–47` — auth endpoints, claim flow),
   [`docs/reference/storage-layout.rst`](../docs/reference/storage-layout.rst)
   (`:15,80` — data model, claim flow; the adoption clause switches with this
   cutover, while the legacy-importer description itself remains until
   [26](26-legacy-registry-importer-removal.md)),
   [`docs/reference/management.rst`](../docs/reference/management.rst)
   (`:16–19` — human management/dashboard surface); the how-to guides —
   [`docs/how-to/publish-documentation.rst`](../docs/how-to/publish-documentation.rst)
   (`:7–35,55–83` — CI environment, publisher CLI, human dashboard surface),
   [`docs/how-to/deploy-the-poc-locally.rst`](../docs/how-to/deploy-the-poc-locally.rst)
   (`:16,43,125` — deploy helper, claim flow),
   [`docs/how-to/manage-control-plane.rst`](../docs/how-to/manage-control-plane.rst)
   (`:76–82` — human management/dashboard surface); and the
   entry/explanation documents — the root [`README.md`](../README.md)
   (`:27–30,58,75–80` — publisher CLI, CI environment) and
   [`DESIGN.md`](../DESIGN.md)
   (`:147,162,198,245,287,303–304,377–379,415` — all four surfaces; facts
   only, rationale not rewritten). Each page keeps its purpose and
   navigation. The four credential surfaces covered — **auth endpoints, CI
   environment, publisher CLI, human management/dashboard** — with the
   management pages switching to D6(c)'s
   **maintainer-and-staff binding/CI-credential CRUD/rotation** (replacing
   the removed rotation field); exact new event/field names are documented
   **only as implemented**
   ([03](03-project-ownership-and-maintainer-model.md) defers the
   audit-event-name detail). **Guide boundary:**
   [18](18-transition-guide-rtd-migration.md)'s transition guide, if it
   exists at this landing, is **swept for staleness** here (Testing below)
   but its content is **18's to edit** (single owner — no duplicate).

For each operation this plan proposes (consuming D6): the required identity
tier (maintainer vs staff), where the check runs (inside the service function,
so API and admin enforce identically), and the audit payload's attribution
field. The maintainer-vs-staff split per operation is *proposed* here and
finalized against D6's resolved policy at design review — D6(c)'s categories
above are already fixed; the remaining rows' splits are not pre-decided in
this document.

## Non-goals

- The identity model/schema — [03](03-project-ownership-and-maintainer-model.md).
- Claim-time approved paths **and the nested-root authorization rule** —
  [04](04-claim-authorization-and-approved-paths.md) (this plan consumes 04's
  model: after it, the publish path never claims).
- The binding/CI-credential **storage** schema, the mapping rules, and the
  source-ref allow-rule — [12](12-branch-tag-version-mapping.md) (this plan
  *enforces* against them; 12's own landing covers the validate helpers and
  recording — the **endpoint/route integration** of those helpers is this
  plan's landing matrix below, never 12's).
- Automatic **trigger** wiring and the full protected-ref gate — [13](13-publish-triggers-on-merge-and-tag.md)
  (this plan ships the **minimal manual-dispatch wiring** — environment-scoped
  cutover pair, triggers unchanged; 13 adds automation on top).
- Reader-facing behavior: nothing in this plan changes what readers see.
- Weakening the deployment bearer gate: it remains the outermost publish gate.

## Proposed approach

One authorization helper in `registry/services.py` consulted by each listed
service function (never in the adapters, preserving the single-rule-location
convention), returning the acting identity for the audit payload; the same
helper family performs the publish-credential verification (bearer + binding
CI secret) and the ①②③ checks at begin and finalize. Rejections raise
`ServiceError` with distinct status/detail so adapters need no changes
(the existing `except services.ServiceError` mapping, e.g.
`server.py:242–245`, carries them). The cutover lands as **one bounded
change**: endpoints, the full removal inventory, and publisher retargeting
together — an intermediate state that accepts both old and new credentials
is explicitly **not** an allowed landing state (the legacy secret is
*replaced*, not phased in as an additional accepted credential).

## Dependencies & coordination

- Hard dependencies: [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md),
  [03](03-project-ownership-and-maintainer-model.md) (the identity model and
  attribution payloads this plan enforces with),
  [04](04-claim-authorization-and-approved-paths.md) (the dashboard-only
  claim model — the cutover deletes the publish-path claim/credential
  machinery, which is only safe once CI never creates roots),
  [12](12-branch-tag-version-mapping.md) (the authorised-repository binding
  + repo-scoped CI credential store, the recorded attestation claims, and
  the source-ref allow-rule this plan's cutover and ①②③ checks read).
- Coordination (soft): [26](26-legacy-registry-importer-removal.md) (same
  claim/services region — rebase order documented there; whichever lands
  first removes the adoption branch);
  [01](01-serving-publication-gating-and-version-enablement.md) (the enable
  /disable toggle joins this plan's operation set as it lands);
  [06](06-default-version-and-root-redirect.md), [10](10-non-default-version-banner.md),
  [12](12-branch-tag-version-mapping.md), [14](14-regex-branch-tag-discovery.md)
  (each plan's new project-scoped mutation joins this table as it lands —
  standing rule above); [13](13-publish-triggers-on-merge-and-tag.md)
  (hard-depends on this plan: it adds automatic triggers and the full
  protected-ref gate on top of this plan's already-scoped manual wiring).

## Affected components

`doc_hosting/registry/services.py` (all listed functions + the
authorization/credential helpers; the removed claim/credential machinery per
the inventory), `doc_hosting/server.py` (begin/finalize request
authentication — the `_require_project_secret` path replaced by the pair
check), `doc_hosting/registry/models.py` (`Project` secret-machinery
removal **and the `UploadSession` credential-generation-stamp field** —
greenfield schema change per the reset expectation below),
`doc_hosting/registry/admin.py` (rotation-field removal; adapters
otherwise already compliant — thin, per convention),
`scripts/publish.py` (credential settings + both request bodies retargeted),
**`.github/workflows/publish-docs.yaml`** (the minimal manual-dispatch
rewiring: environment-scoped pair + permitted-ref boundary; triggers
unchanged — verified filename), the **GitHub environment configuration**
(permitted-ref deployment protection — execution-time configuration
evidence), **`scripts/deploy.py`** (its `PROJECT_SECRET` generation and
printed setup guidance
([`:704–710,1060–1101`](../scripts/deploy.py)) retarget to the new pair — a
future execution-time change recorded as plan instruction only),
**the integration fixture/suite**
([`tests/integration/conftest.py`](../tests/integration/conftest.py),
[`tests/integration/test_publish_flow.py`](../tests/integration/test_publish_flow.py) —
the legacy-credential fixtures and assertions migrate per Testing), **the
user-facing credential documentation** of Scope item 8 (the eleven
documents — updated in the same landing state, source-synced with the
landed endpoints, publisher, CI environment, and management surfaces), and
`tests/unit/`.

## Data model change & development-reset expectation

Schema change (greenfield — normal schema changes land on fresh or manually
reset state; no history to convert): **removal** of the legacy per-project
secret machinery (`Project.secret_hash` and its accessors) **and addition**
of the `UploadSession` **credential-generation-stamp** field (Scope item 5 —
a non-secret marker; never stores credential material). The manual
workflow's environment configuration (permitted-ref boundary) is
configuration evidence, recorded with execution. No secret values exist to
preserve (the service is not deployed); no migration, backfill, or
dual-credential transition state is proposed or permitted. Legacy-begun
pending sessions are never backfilled into the new model (Scope item 5).

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- D6's **context guardrail**: the service is deployed internally and the
  dashboard is not publicly accessible; the relaxed posture is accepted on
  that basis only — no authentication is removed, and no change to publicly
  served content is implied. The cutover **replaces** one credential with
  another; it removes no authentication step.
- Publish-time self-reported fields are **claims, not cryptographic proof**
  (D6(b)); enforcement treats them as recorded claims with the
  prevent-and-flag conditions above, never as verified identity.
- Fail closed on every listed operation: unresolvable identity ⇒ reject, never
  allow; a missing/unknown binding, a missing CI secret, or a presented
  legacy `project_secret` ⇒ reject at **both** begin and finalize;
  staff-only surfaces keep requiring staff (Django admin's built-in
  gate) *plus* the operation-level rule where D6 says so.
- Attribution must survive concurrent mutations (no cross-request identity
  leakage); no secrets in payloads; constant-time comparisons where tokens
  are compared (existing `secrets.compare_digest` convention,
  [`server.py:142`](../doc_hosting/server.py)) — the CI-secret comparison
  follows it.
- Immutable audit: attribution fields append with the event, never update it.
- The removal diff must not appear in logs or audit payloads with secret
  values; hashed-at-rest posture for the binding's CI secret lives in
  [12](12-branch-tag-version-mapping.md)'s store.
- **The environment boundary is fail-closed from this plan's landing:** a
  GitHub environment with no matching permitted-ref rule exposes **no**
  secrets; the permitted-ref set is explicit and minimal (the protected
  publishing branch); the negative tests in the Testing section prove
  neither credential is obtainable from an outside ref, an
  unprotected-branch workflow, or a fork — **before** the cutover is
  considered operational.

## Rollback

Per standing rule 1 (fail-closed rollback — see [README](README.md)): this
plan installs **authorization guards and the credential cutover**, so a bare
revert is prohibited once landed — reverting would restore the
pre-enforcement behavior (unauthorized mutations accepted) or the legacy
`project_secret` as an accepted credential while the mutation routes remain
available. A data reset **cannot** be the protection: it does not remove a
reverted open route or a reverted legacy-credential acceptance from the API.
The rollback is exactly one of:

- **(a) retain the guards:** revert only non-guard commits, keeping the
  authorization checks, the credential-pair enforcement, the legacy-secret
  rejection, and their negative tests in place; or
- **(b) stop the affected mutation routes first:** an explicit operator
  action disables the publish begin/finalize routes (and, where implicated,
  the admin mutation surfaces) or stops the service; then revert; then
  **prove** with this plan's negative-test matrix that an unauthorized
  identity is still rejected on every operation in the table, that the
  legacy `project_secret` is still rejected at **both** publish endpoints,
  and that the ①② hard rejects still hold; then re-enable.

The negative tests are the **evidence** the old paths stayed closed, never
the protection itself. Partial rollback states never widen access.

## Testing plan

**Rollout execution: group-final.** The cutover negative
matrix, the route-integration prevent-and-flag matrix, and the
manual-dispatch success test run **only after the cutover commit** —
pipeline success exists only post-cutover, followed by the **explicit
authorized enablement** before any serve assertion (never silent
auto-enable). The hold-lift atomicity test spans the boundary: its held half
runs before the commit (begin/finalize stay held even with a would-be-valid
new pair), its lift half after. **The complete existing integration suite —
meaning the full suite as it exists at group-final: `tests/unit` plus the
integration suite (`tests/integration/`) — runs here, at group-final, with
the valid new pair**, against a deployment the environment provides (the
service is not deployed; a future execution-time exercise, never a run
claimed executed by this plan text) (04's window claims no full-suite pass):
the publish-positive tests made hold-aware for the window (04's
deployment-phase fixture switch) assert success again, and the
**legacy-credential positive tests are removed/replaced by mapped new-pair
equivalents** (equivalent coverage recorded per test — **no blanket
skip/xfail** anywhere).

**Integration-suite migration (this plan owns the fixture/suite rework;
[21](21-juju-integration-validation.md) executes the migrated suite and
never modifies it — its non-goal stands):**

- **Dashboard pre-claim:** the suite's root is **pre-claimed through the
  dashboard by a privileged account** before the run (per
  [04](04-claim-authorization-and-approved-paths.md)/D1 — never
  claim-by-first-publish; after 04, CI never creates roots).
- **New pair + approved source binding:** the fixture's hard-coded
  `PROJECT_SECRET` (`tests/integration/conftest.py:43,229`) is replaced by
  the cutover pair (deployment bearer token + the **approved source
  binding's** repo-scoped CI secret), and each legacy positive assertion
  (`test_integration_publish_checks_both_credentials`) gains a **negative
  old-secret assertion** (a request carrying only the legacy
  `project_secret` → reject at both endpoints) — **replaced 1:1, coverage
  preserved, never blanket-removed**.
- **Safe version label:** the suite publishes and serves a **safe,
  non-reserved custom version label** — never `default`/`stable`/`latest`
  (D2 reserves those markers; the suite's current `latest` cannot be enabled
  once [08](08-versioning-schema-and-ordering.md) has landed without a safe
  alias), with a safe alias if the source ref requires one.
- **Explicit enable before serve:** the serve/media assertions run only
  after the **explicit authorized enablement** (D2 rule 1 — recorded, never
  silent auto-enable).
- **`scripts/deploy.py`:** its `PROJECT_SECRET` generation and printed
  guidance (Scope item 4) move to the new pair in the same change — a future
  execution-time change recorded as plan instruction only here.

Owner of post-group revalidation:
[13](13-publish-triggers-on-merge-and-tag.md) (extends the environment
boundary to automatic triggers) and
[22](22-github-actions-publish-validation.md) (owned after-group re-run).

- Unit, per operation in the table (including publication deletion, project
  deletion, and both domain-change paths): an authorized identity succeeds
  with attribution in the audit payload; an unauthorized identity is rejected
  with the defined error and no mutation occurred (verify storage untouched
  where applicable — for deletions, the row still exists after rejection).
- Unit: admin and API paths enforce identically (same service function —
  assert via both adapters where both exist).
- Unit: staff-only operations remain staff-gated when D6's tier says so.
- **Credential cutover matrix (required; asserted at BOTH begin and
  finalize):** a request omitting the CI secret → reject; a request carrying
  only the legacy `project_secret` → reject (it is not accepted as
  authentication); a request carrying a **different** binding's CI secret →
  reject; bearer token omitted → reject; the correct pair (bearer + the
  attested binding's CI secret) → proceed.
- **Existing-project authorization (required):** a publish to an existing
  project whose attested binding is **not authorised for that project** →
  reject at begin and at finalize (the ① rule — this replaces the old
  `check_secret` ownership proof; the legacy secret value itself is never
  consulted).
- **Claim-boundary negative tests (required, route-level, post-04 state):**
  a publish to an **unclaimed root** → fails (CI never creates roots, per
  [04](04-claim-authorization-and-approved-paths.md)); a publish path can
  **never** create a nested root (the claim surface is dashboard-only —
  unauthorized nested-root creation is impossible at the API; the
  nested-root **claim** rule itself is 04's own acceptance).
- **Prevent-and-flag (required, route-integration — this plan's landing
  matrix):** ① attested repository ≠ stored binding (or binding not
  authorised for the project) → hard reject + flagged; ② ref fails the
  project's source-ref allow-rule → hard reject + flagged; ③
  source-mismatch replacement → prevented until a maintainer/staff
  approval, which updates the approved provenance while the version keeps
  its identity and URL; same-source new commit → ordinary replacement; an
  approval never overrides ①②. These are **route-integration** tests:
  [12](12-branch-tag-version-mapping.md)'s helpers exercised through the
  begin/finalize endpoints.
- **Failed-finalize state (required):** a begin that passes and a finalize
  that fails the pair leaves the `UploadSession` **pending** (begin created
  it — `services.py:355–365` — and finalize's failure never deletes it;
  retryable until its existing expiry) with **no completed publication, no
  served-object membership recorded, no provenance update, and no credential
  bypass** — never assert "no session."
- **Session generation marker (required — explicit detection, never
  opaque):** a session begun under the **legacy** credential model (older
  or **missing** generation stamp) is rejected at finalize with a
  **distinct, actionable error — even when a newly valid bearer+binding
  pair is presented**; a session begun under the **current** generation
  with the valid pair finalizes; both failure cases still leave the session
  pending with zero mutation (no publication, no membership, no provenance
  change, no credential bypass, no auto-deletion).
- **Manual-workflow continuity (required):** the current dispatch-only
  workflow runs successfully under the rewired credentials in the same
  landing state. The serving check is **D2-rule-1 honest**: a **fresh
  root**'s publish is followed by an **explicit authorized enablement**
  (a maintainer/staff enable action per D2 rule 1 — recorded; **never a
  silent auto-enable**) before the serve assertion — or the test uses an
  **already-enabled replacement** fixture; a fresh publish that was never
  enabled serves **404** until enabled. Evidence: the recorded run (build →
  publish → enable → serve), plus the environment-boundary proof: the pair
  is **not** repository-scoped, and no trigger was added.
- **Documentation-source comparison and bounded sweep (required, at this
  plan's landing):** every active credential example, setting name, and
  instruction in the Scope-item-8 documents is compared against the landed
  endpoints, publisher, CI environment, and management surfaces, followed by
  a **bounded sweep** of the active product documentation (`docs/`, root
  `README.md`, `DESIGN.md`) for affirmative legacy
  authentication/claim/rotation instructions (`project_secret`,
  `PROJECT_SECRET`, `DOC_HOSTING_PROJECT_SECRET`, secret-rotation and
  claim-by-first-publish phrasing). Each remaining hit is either corrected
  in the same landing state or recorded as an allowed historical or
  explicitly-rejected mention ([26](26-legacy-registry-importer-removal.md)'s
  legacy-importer description and the `_registry` reservation stay 26's
  scope). **If
  [18](18-transition-guide-rtd-migration.md)'s guide exists under
  `docs/how-to/` at this landing (its filename is 18's authoring decision),
  the sweep includes it and any stale active credential instruction is
  flagged for 18's same-landing update; an absent guide is recorded as such
  and never blocks this plan.** The sweep output is attached as evidence.
- **Documentation checks (required, at this plan's landing, using the
  repository's existing documented tooling only):** `uv sync --group docs`;
  generate the Vale configuration with the existing `docs/Makefile`
  `vale-install` target (runs `docs/_dev/get_vale_conf.py`, cloning the
  upstream Canonical style-guide repository — **network access required**);
  then `uv run --group docs sphinx-build --fail-on-warning --keep-going -b dirhtml docs docs/_build`;
  `uv run --group docs sphinx-build -b linkcheck -q docs docs/_build/linkcheck`;
  `uv run --group docs vale --config=docs/_dev/vale.ini --glob='*.{md,rst}' README.md docs`
  (commands per
  [`docs/how-to/build-and-check-the-docs.rst`](../docs/how-to/build-and-check-the-docs.rst)
  and [`docs/Makefile`](../docs/Makefile); **no Sphinx tooling change**). If
  the network dependency is unavailable at execution, the affected check is
  recorded as **blocked** with the reason — never silently passed.
- **Environment-boundary negatives (required, at this plan's own landing —
  the cutover is not operational without them):** a `workflow_dispatch`
  from a **non-permitted ref**, a workflow file added on an **unprotected
  branch**, and a **fork** run each receive **neither** credential (run
  logs show zero secret availability).
- **Hold-lift atomicity (required):** the
  [04](04-claim-authorization-and-approved-paths.md) interim hold ends
  **only** with this plan's verified cutover: before the landing commit,
  begin/finalize remain held even with what would be a valid new pair;
  after it, the verified new pair proceeds at **both** endpoints (the lift
  is one atomic motion — never one endpoint lifted while the other holds);
  an unauthorized identity (bad bearer, wrong binding's secret, legacy
  `project_secret`) is **still rejected** after the lift.
- Unit (standing rule): each new mutation landing from 06/10/12/14 has a
  corresponding table row and enforcement test at the time it lands.
- Unit (removal completeness): no code path reads `secret_hash` /
  `set_secret` / `check_secret` / `secret_claimed` / the rotation field after
  the cutover (full-inventory grep over `doc_hosting/`, `scripts/`,
  `.github/`); the publisher's request bodies carry the pair, not the legacy
  field.
- `uv run pytest tests/unit` green; PostgreSQL CI for the
  concurrency-sensitive state machines.

## Acceptance criteria

- [ ] Every operation in the table — including publication deletion, project
      deletion, and domain changes via both the admin and publish paths —
      rejects an identity that D6's policy does not authorize for it, with no
      partial mutation.
- [ ] Every authorized mutation of a listed operation records the acting
      identity in its audit event.
- [ ] API and admin enforce identically (single rule location verified by
      tests exercising both adapters).
- [ ] **Both publish endpoints authenticate exactly the deployment bearer
      token plus the attested binding's repository-scoped CI secret; the
      legacy `project_secret` is rejected at begin and at finalize** (the
      full negative matrix above passes at both endpoints); **every** legacy
      secret use — the endpoint request surface, the `_resolve_project_for_publication`
      and `_claim_root` checks, the finalize re-authentication/defensive
      branches, the admin rotation surface, the model field/accessors — is
      removed or replaced per the verified inventory.
- [ ] **Existing-project authorization holds without the legacy secret:** a
      publish naming a binding not authorised for the target project is
      rejected at both endpoints; the old secret value is never consulted.
- [ ] **Claim boundary preserved:** an unclaimed-root publish fails (04's
      model); the API exposes no claim path (nested or otherwise) to any
      publish credential; the structural shadow/nesting rules and the
      claim-lock serialization are unchanged.
- [ ] **A failed finalize leaves the session pending** (retryable until
      expiry; never auto-deleted by the failure) with no publication, no
      membership, no provenance change; **a legacy-begun pending session
      (older or missing generation stamp) is rejected with a distinct,
      actionable error even when a newly valid pair is presented**, while a
      current-generation session with the valid pair finalizes (no
      backfill, no grandfathering).
- [ ] **The 04 interim hold ends only with this plan's verified cutover,
      atomically:** before it, begin/finalize remain held even with a
      would-be-valid new pair; after it, the verified pair proceeds at
      **both** endpoints (never one lifted while the other holds); every
      unauthorized combination is still rejected after the lift.
- [ ] The ①②③ prevent-and-flag conditions behave as specified at the routes
      (①② hard rejects; ③ approval-gated with provenance update and version
      identity/URL preserved; same-source re-publish ordinary).
- [ ] The publisher publishes with the retargeted pair; no accepted
      credential combination other than the pair exists (no third
      credential); **the current dispatch-only workflow succeeds under the
      rewired, environment-scoped credentials in the same landing state**
      (recorded run: build → publish → **explicit authorized enablement** →
      serve — never silent auto-enable), with no repository-secret-scope
      fallback and no trigger added; **the environment-boundary negatives
      pass at this plan's own landing** (outside-ref dispatch,
      unprotected-branch workflow, fork run — each receives neither
      credential).
- [ ] The Scope-item-8 documents describe exactly the landed credential pair
      at **both** publish endpoints across all four surfaces — including the
      management pages' D6(c) binding-credential management replacing the
      removed rotation field; no page instructs the legacy pair as an accepted
      credential; the bounded sweep shows no uncategorized affirmative legacy
      instruction, **and its conditional guide clause is discharged** (guide
      present ⇒ flagged/stale-free through 18's same-landing update; guide
      absent ⇒ recorded, non-blocking); the documentation checks pass with
      their Vale-configuration prerequisite generated (or any
      network-blocked check recorded as blocked).
- [ ] The standing rule is enforced: no new project-scoped mutation from
      06/10/12/14 (or the D2/D3/D6 categories: aliases, markers, bindings/
      credentials, approvals, memberships, rosters) lands outside the table.
- [ ] The decided D6(c) tier assignments are enforced exactly as fixed above.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

D6's resolution (linked); the finalized operation → tier table (including the
deferred pre-existing-operation splits — the project-secret rotation
ownership question is subsumed by the confirmed credential model); CI run
link; the cutover negative-matrix output for **both** endpoints; the
full-inventory removal grep output; audit samples per operation class.
