# Plan 08 — Minimal publish-credential cutover

## Status

Proposed — not implemented. Aligned with
[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)
(DECIDED — not implemented, amended per the updated-requirements precedence —
revision pending owner approval) and consuming
[D1](decisions/D1-approved-paths.md) (DECIDED — not implemented, amended per
the updated-requirements precedence — revision pending owner approval).

**Plan type:** Engineering (minimal security switch). **Lineage:** supersedes
the publish-path scope of old plan 04 and the credential-cutover,
credential-documentation, deploy-helper, and fixture-migration scope of old
plan 05 (the split in the updated-requirements replan; the revision-2
separate credential-docs and integration-suite-migration artifacts are
**folded into this plan and removed** — they are essential to the cutover's
own truthful completion, so they are this plan's landing scope).

## Traceability

**Requirements (updated):** CORE-SEC-1 (the credential pair at both publish
endpoints), CORE-CONF-1/2 (the approval **enforcement** — CORE-CONF-2's
guarantee becomes true here), CORE-CONF-1a (the approval-boundary negatives),
CORE-AC-2 (unauthorized publishes rejected), CORE-ACC-1 (the
credential-documentation cutover across the eleven documents); supports
CORE-SEC-2 (the pair and the approval guarantee rejecting unauthorized
publishes).

**Register:** A1 (the enforcement half), A19-adjacent (the bounded
legacy-instruction sweep). **Legacy IDs:** RK-3, SC-1's publish-path scope —
historical cross-reference only (the old assessment basis is a deleted
working-tree file; state at git `133a78f`).

## Background & evidence

- Current publish authentication (verified): both publish endpoints demand
  the deployment bearer token plus a per-project `project_secret` —
  begin at [`server.py:210–245`](../doc_hosting/server.py)
  (`_require_project_secret` at `:147–151`, called at `:225`) and finalize at
  `server.py:247–282` (called at `:264`).
- **Every use of the legacy secret (verified by source grep):** request body
  fields `server.py:66,73`; `_resolve_project_for_publication`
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
  itself — `Project.secret_hash` ([`models.py:42`](../doc_hosting/registry/models.py)),
  `set_secret`/`check_secret` (`models.py:60–68`) and the `secret_claimed`
  property (`models.py:70–72`), plus the historical
  `migrations/0001_initial.py:22` field definition (regenerated on fresh
  state, never edited); the publisher's settings and both request bodies
  ([`scripts/publish.py:106–134,176–187,250–296`](../scripts/publish.py));
  the supplied workflow's env wiring
  ([`.github/workflows/publish-docs.yaml:41–50`](../.github/workflows/publish-docs.yaml)).
- The approval machinery ([06](06-project-registration-and-approval-flow.md))
  and the operation-authorization helper ([07](07-operation-authorization-enforcement.md))
  have landed; the binding/credential/claims store
  ([05](05-branch-tag-version-mapping.md)) exists to authenticate against.

## Decision gates

[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md) as
amended — the credential model (user-confirmed: "Keep deployment bearer
token"): both publish endpoints authenticate the **deployment bearer token
(kept)** plus the **repository-scoped CI secret** of the authorised-repository
binding the publish attests to — the CI secret **replaces** the legacy
per-project secret; it is **not** a third credential. [D1](decisions/D1-approved-paths.md)
as amended — the approval guarantee: a publish to an unclaimed/unapproved
root fails (pending, rejected, or never-requested); **CI never creates
roots**. Both amendments' banner: "Revision proposed per the
updated-requirements precedence — pending owner approval." This plan consumes
both records as amended and re-decides nothing.

## Goal & bounded outcome

**The one minimal, justified, indivisible credential switch, owning its own
truthful completion:**

1. **Both publish endpoints authenticate exactly the pair:** the deployment
   bearer token **plus** the attested binding's repository-scoped CI secret.
   The legacy `project_secret` is **rejected as authentication at both
   endpoints** (replaced, not retained; no third credential).
2. **Claim-by-first-publish and all legacy-secret machinery are removed:**
   the verified inventory above (`_claim_root`'s secret checks, the
   adoption branch, the rotation surface, the model field/accessors, the
   request fields and their call sites) — deleted outright, with no interim
   open state.
3. **CI never creates roots; a publish to an unclaimed/unapproved root
   fails** — the approval guarantee of CORE-CONF-2 becomes **live at this
   plan's landing**: a publish to a root whose registration request is
   **pending**, was **rejected**, or was **never requested** fails (at the
   route **and** service level, audited) — [06](06-project-registration-and-approval-flow.md)
   created the machinery; this plan makes the guarantee true.
4. **The ①②③ prevent-and-flag conditions enforce at the routes**
   (route-integration of [05](05-branch-tag-version-mapping.md)'s helpers;
   the ③ approval action is [07](07-operation-authorization-enforcement.md)'s,
   whose tier it enforces).
5. **The session credential-generation marker rejects legacy-begun
   sessions** (distinct, actionable; no backfill, no grandfathering).
6. **`publish.py` and the dispatch workflow are retargeted in the same
   landing**, with the environment-scoped permitted-ref boundary and its
   negative tests.

**At this plan's own landing, everything needed for truthful completion
lands with it:**

- **(i) The eleven-document credential documentation cutover**
  (old plan 05's Scope item 8 verified list — the removed revision-2
  credential-docs artifact whose scope folds into this plan per the
  [lineage map](000-traceability-index.md); the list is reproduced in
  full below, owned here): the credential instructions in the existing product
  documentation are replaced to describe exactly the landed pair across all
  four credential surfaces — **auth endpoints, CI environment, publisher
  CLI, human management/dashboard** — with the bounded legacy-instruction
  sweep, the conditional transition-guide clause, and the repository
  documentation checks passing. The eleven documents (anchors verified
  against the current runtime — [`server.py:225,264`](../doc_hosting/server.py)
  still demand the legacy pair; **no product documentation changes now**):
  the reference pages —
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
  [39](39-legacy-registry-importer-stack-removal.md)),
  [`docs/reference/management.rst`](../docs/reference/management.rst)
  (`:16–19` — human management/dashboard surface); the how-to guides —
  [`docs/how-to/publish-documentation.rst`](../docs/how-to/publish-documentation.rst)
  (`:7–35,55–83` — CI environment, publisher CLI, human dashboard surface),
  [`docs/how-to/deploy-the-poc-locally.rst`](../docs/how-to/deploy-the-poc-locally.rst)
  (`:16,43–61,131` — do-not-expose warning, the deploy/recover helpers'
  `PROJECT_SECRET` handling including the recovery instructions, and the
  publish-and-verify section; anchors are the **current-verified** line
  numbers — the concurrent external edit shifted the earlier `:125` to
  `:131`),
  [`docs/how-to/manage-control-plane.rst`](../docs/how-to/manage-control-plane.rst)
  (`:76–82` — human management/dashboard surface); and the entry/explanation
  documents — the root [`README.md`](../README.md)
  (`:27–30,58,75–80` — publisher CLI, CI environment) and
  [`DESIGN.md`](../DESIGN.md)
  (`:147,162,198,245,287,303–304,377–379,415` — all four surfaces; facts
  only, rationale not rewritten). Each page keeps its purpose and
  navigation. The management pages switch to D6(c)'s
  **maintainer-and-staff binding/CI-credential CRUD/rotation** (replacing
  the removed rotation field); exact new event/field names are documented
  **only as implemented** ([03](03-project-ownership-and-maintainer-model.md)
  defers the audit-event-name detail). **Guide boundary:**
  [22](22-transition-guide-rtd-migration.md)'s transition guide, if it
  exists at this landing, is **swept for staleness** here (Testing below)
  but its content is **22's to edit** (single owner — no duplicate).
- **(ii) `scripts/deploy.py`'s and `scripts/recover_deploy_env.py`'s
  `PROJECT_SECRET` generation/restore surfaces and printed setup guidance
  retarget to the new pair** (execution-time change recorded here as plan
  instruction; anchors
  [`scripts/deploy.py:704–710,1060–1101`](../scripts/deploy.py) and
  [`scripts/recover_deploy_env.py:46–62,120,147–148`](../scripts/recover_deploy_env.py)
  — no code change now).
- **(iii) The integration-fixture migration:** the integration suite's
  root is **pre-claimed through the approval flow** (a staff approval per
  [06](06-project-registration-and-approval-flow.md)/D1 — never
  claim-by-first-publish); the fixture's hard-coded `PROJECT_SECRET`
  ([`tests/integration/conftest.py:43,229`](../tests/integration/conftest.py))
  is replaced by the cutover pair (deployment bearer token + the **approved
  source binding's** repo-scoped CI secret); **and
  `scripts/recover_deploy_env.py` with its tests** (adversarial finding 11):
  the recovery script's `PROJECT_SECRET` generation/restore surface
  ([`--new-project-secret`, `--project-secret-file`,
  `choose_project_secret`](../scripts/recover_deploy_env.py)) and
  [`tests/unit/test_recover_deploy_env.py`](../tests/unit/test_recover_deploy_env.py)
  retarget to the new pair in the same landing — the recovery tooling must
  never regenerate or restore the rejected legacy credential; each legacy positive assertion
  (`test_integration_publish_checks_both_credentials`,
  [`tests/integration/test_publish_flow.py:56–60,93–98,156–209`](../tests/integration/test_publish_flow.py))
  is **replaced 1:1 by mapped new-pair equivalents with negative old-secret
  assertions** (a request carrying only the legacy `project_secret` →
  reject at both endpoints) — coverage preserved, never blanket-removed;
  the suite publishes and serves a **safe, non-reserved version label**;
  and serve assertions run only after the **explicit authorized
  enablement** (D2 rule 1 — recorded, never silent auto-enable).
- **(iv) The full unit + integration suites are green** with the valid new
  pair against a deployment the environment provides (the service is not
  deployed; a future execution-time exercise, never a run claimed executed
  by this plan text), recorded with the run.

**Indivisibility justification (recorded):** the endpoint pair, the
legacy-machinery removal, the publisher/workflow retargeting, and the
docs/deploy-helper truthfulness must switch atomically — accepting both
credentials violates the replacement policy (the legacy secret is replaced,
not a third credential); rejecting legacy before accepting the new pair
breaks all publishing; a retargeted publisher fails against uncut
endpoints; and product documentation or a deployment helper that still
instructs the rejected secret is a live security-guidance defect, not an
editorial lag. Everything separable (registration machinery
[06](06-project-registration-and-approval-flow.md), the authorization table
[07](07-operation-authorization-enforcement.md)) was separated; what
remains is the irreducible minimal switch. **There is no hold and no
window:** pre-landing the legacy pair works (current posture); post-landing
only the new pair works.

## Scope

1. **Endpoint authentication (both, verified surfaces):** begin
   (`server.py:210–245`) and finalize (`server.py:247–282`) each authenticate
   (a) the deployment bearer token (unchanged — `_require_publish_token`,
   `server.py:135–144`) **and** (b) the **repository-scoped CI secret** of
   the authorised-repository binding named by the publish's attestation
   (bound per [05](05-branch-tag-version-mapping.md)'s store; compared
   constant-time against the binding's stored hash; never logged). **Both**
   endpoints enforce the pair — the check is *verified behavior* of the
   cutover, not a descriptive note. This **replaces** the existing-project
   `check_secret` authentications at `_resolve_project_for_publication`
   (`services.py:147`) and `finalize_upload` (`services.py:512–514`).
2. **Legacy secret rejected:** `project_secret` is **not accepted** as
   authentication at either endpoint — a begin or finalize carrying only the
   legacy secret fails closed; the pair above is the **complete** credential
   set (no third credential).
3. **Approval-boundary enforcement (the publish-path denial that makes
   CORE-CONF-2's guarantee true):** a publish to a root is accepted only if
   the root resolves to an **approved project** (06's approved-row
   unadoptable guard is subsumed here: its check lives in the same legacy
   authentication paths this cutover deletes wholesale, replaced by the
   approval-boundary rejection below) — a publish to a root whose
   registration request is **pending** fails; to a root whose request was
   **rejected** fails; to a **never-requested** root fails — each at the
   route **and** service level (a direct service call is blocked
   identically), audited, fail-closed, distinct from shadow (409) and
   credential (403) errors, and never distinguishable to an *unauthenticated*
   caller (the bearer gate still runs first). **CI never creates roots:** no
   publish credential can create a root — the claim-by-first-publish route
   is deleted; the advisory claim-lock serialization is preserved
   (an approval racing a legacy claim attempt — during the same landing's
   transition, e.g. a claim in flight at deploy time — yields **exactly one
   outcome** through the same lock). The structural shadow/nesting rules
   are preserved.
4. **Complete removal inventory (verified by source grep — not just the
   endpoints/models):** the request-field requirement `_require_project_secret`
   (`server.py:147–151`), the `project_secret` body fields
   (`server.py:66,73`) and both call sites (`server.py:225` begin, `:264`
   finalize); the `_resolve_project_for_publication` secret checks
   (`services.py:147`) and its legacy adoption branch
   (`services.py:149–157` — coordination with
   [39](39-legacy-registry-importer-stack-removal.md): whichever of 39 and
   this plan lands first removes it, the other rebases); the `_claim_root`
   secret-based checks and fresh-claim `set_secret`
   (`services.py:222–234`); the `finalize_upload` re-authentication and
   defensive branch (`services.py:512–520`, re-reviewed at execution: with
   no secret-less project state reachable, keep-or-remove is recorded); the
   admin write-only rotation field and its save path
   ([`admin.py:54–68,119–140`](../doc_hosting/registry/admin.py) — the
   operation table's "Secret rotation" row dies with them); the storage
   machinery (`models.py:42` `secret_hash`, `set_secret`/`check_secret`
   `models.py:60–68`, the `secret_claimed` property `models.py:70–72`); the
   historical `migrations/0001_initial.py:22` field definition
   (**regenerated on fresh state, never edited**); the publisher's
   credential surface (item 6); the integration fixture's hard-coded
   `PROJECT_SECRET` and legacy 403/422 `project_secret` semantics (item
   (iii) above); and **both deploy helpers' `PROJECT_SECRET` surfaces** —
   `scripts/deploy.py`'s generation/printed guidance and
   `scripts/recover_deploy_env.py`'s generation/restore surface with its
   tests (adversarial finding 11) — (item (ii) above — future
   execution-time changes recorded as plan instruction only, no code
   changes now).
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
   normally. The rejected session fails closed, is **never deleted by the
   failed finalize**, performs **no mutation** of any source/version state
   (no publication row, no served-object membership, no provenance update),
   and remains pending until its existing expiry (`models.py:133`), its
   staged bytes falling to [02](02-atomic-publication-content-switch.md)'s
   guarded staging cleanup. **No historical migration/backfill:** the
   marker applies to new sessions; pre-cutover pending sessions are simply
   rejected (greenfield: the manual development reset disposes of them).
   *Optional ownership detail (recorded at review, never a product
   decision):* binding-credential **revocation semantics** — rotating a
   binding's CI secret may invalidate sessions begun under the rotated
   generation, reusing the same marker comparison.
6. **Publisher AND supplied manual-workflow retargeting (same commit — the
   manual workflow is never left broken):** `scripts/publish.py` publishes
   with the **API token + the binding's CI secret** (settings/env and both
   request bodies — `scripts/publish.py:106–134,176–187,250–296`; exact
   field names are engineering-settled at review; the *pair* is D6's fixed
   policy). **The current dispatch-only workflow
   ([`.github/workflows/publish-docs.yaml`](../.github/workflows/publish-docs.yaml)
   — verified: `workflow_dispatch`-only, env at `:41–50`) is rewired in the
   same change** with a **fail-closed permitted-ref boundary from this
   plan's own landing** ([14](14-publish-triggers-on-merge-and-tag.md)'s
   gate specifics reused equivalently, mandated now — **no new product
   choice**):
   - The cutover pair lives in a **GitHub environment** whose **deployment
     protection rules permit exactly the currently-claimed publishing
     ref(s)** (the protected branch) — a **platform trust/policy
     mechanism** (GitHub environment deployment protection), **distinct
     from** [05](05-branch-tag-version-mapping.md)'s API-acceptance-side
     source-ref allow-rule: the environment gates **credential
     distribution by ref trust**; the allow-rule gates **source
     acceptance**; neither implies the other.
   - **Workflow inputs are controlled:** the dispatch inputs cannot steer
     credentials outside the permitted refs (a dispatch from a non-permitted
     ref simply receives no environment secrets).
   - **Negative tests at this plan's own landing (required, before the
     cutover is considered operational):** a `workflow_dispatch` from a
     **non-permitted ref** and a workflow file added on an **unprotected
     branch** (and any **fork** run) receive **neither** credential — run
     logs evidence zero secret availability.
   - **Never** a repository-secret-scope fallback; no other credential
     added.
   - **Triggers are unchanged** (still dispatch-only): automatic triggers
     and the full protected-ref *trigger* boundary are
     [14](14-publish-triggers-on-merge-and-tag.md)'s — 14 **extends** this
     already-established secret boundary to the automatic triggers; it
     never first-establishes it. An observable **manual-dispatch success
     test** under the new wiring is part of this plan's acceptance (with
     the enablement step of the Testing section); no interim state contains
     an unscoped secret.
7. **Publish-path domain rewrite removed (adversarial finding 4):** the
   finalize-time domain rewrite (`_apply_publication_domain`,
   [`services.py:179–183`](../doc_hosting/registry/services.py)) is legacy
   CI-driven behavior that contradicts 07's domain-change design gate (a
   CI identity is never staff): at this cutover, **publishing no longer
   changes the project's domain** — the domain is set through the staff
   admin path per [07](07-operation-authorization-enforcement.md)'s tier
   table. The existing
   [`test_finalize_applies_the_session_domain`](../tests/unit/test_uploads.py)
   is **replaced 1:1** with its mapped negative (a publish carrying a
   session domain does not change the project's domain; a staff-set domain
   persists through publishes) — coverage preserved, never
   blanket-removed.
8. **Publish-path prevent-and-flag (D6(b), fixed policy — route integration
   of [05](05-branch-tag-version-mapping.md)'s helpers):** publish
   begin/finalize additionally enforce — ① the self-reported repository ≠
   the stored authorised-repository binding **or the binding is not
   authorised for the published project**; ② the branch/tag is not allowed
   by the project's configured source-ref rules (optional,
   acceptance-only per D2(a) — [05](05-branch-tag-version-mapping.md)'s);
   ③ the publish replaces an existing version whose recorded source
   mismatches. ① and ② are **hard rejects**; ③ is overridable by a
   maintainer/staff approval ([07](07-operation-authorization-enforcement.md)'s
   tier), which updates the **approved publishing provenance while the
   version keeps its identity and URL**; a new commit from the *same*
   source is an ordinary replacement, never a conflict; approval **never**
   overrides ①②. The self-reported fields (repository, branch-or-tag,
   commit hash) are recorded **claims, not cryptographic proof** — no
   verified-identity mechanism is adopted.

## Non-goals

- The identity model — [03](03-project-ownership-and-maintainer-model.md); the
  registration machinery — [06](06-project-registration-and-approval-flow.md);
  the authorization tier table — [07](07-operation-authorization-enforcement.md)
  (all landed; this plan consumes them).
- Automatic **trigger** wiring and the full protected-ref gate —
  [14](14-publish-triggers-on-merge-and-tag.md) (this plan ships the
  **minimal manual-dispatch wiring** — environment-scoped cutover pair,
  triggers unchanged; 14 adds automation on top).
- Multi-project, PDF, or custom-build workflow variants —
  [17](17-multi-project-repository-publishing.md)/[13](13-pdf-publishing-serving-and-reader-affordance.md)/[18](18-custom-build-commands.md).
- Reader-facing behavior: nothing in this plan changes what readers see.
- Weakening the deployment bearer gate: it remains the outermost publish gate.

## Proposed approach

One authorization helper family in `registry/services.py` consulted by each
publish-path service function (never in the adapters, preserving the
single-rule-location convention), performing the pair verification
(bearer + binding CI secret) and the ①②③/approval-boundary checks at begin
and finalize; rejections raise `ServiceError` with distinct status/detail so
adapters need no changes (the existing `except services.ServiceError`
mapping, e.g. `server.py:242–245`, carries them). The cutover lands as
**one bounded change**: endpoints, the full removal inventory, the
publisher/workflow retargeting, the documentation cutover, the deploy-helper
retargeting, and the fixture migration together — an intermediate state that
accepts both old and new credentials is explicitly **not** an allowed landing
state (the legacy secret is *replaced*, not phased in as an additional
accepted credential), and no state exists where endpoints reject the legacy
secret while docs, the deploy helper, fixtures, or suites still instruct it.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 05, 06, 07 — the binding/credential/claims store the pair and prevent-and-flag checks read; the approval flow the denial references; the approval action and tier helper the route integration consumes.
- Ordering note: prerequisites 05/06/07 (and their chains) complete first;
  [14](14-publish-triggers-on-merge-and-tag.md) and the publish-dependent
  validation plans ([33](33-juju-integration-validation.md)/[34](34-github-actions-publish-validation.md)/[36](36-build-ready-to-publicly-served-benchmark.md))
  land after this plan. No coupled-landing mechanism of any kind exists — this plan **is** the single switch (the [README](README.md)
  ordering contract).
- Coordination (soft): [39](39-legacy-registry-importer-stack-removal.md)
  (same claim/services region — rebase order documented there; whichever
  lands first removes the adoption branch);
  [14](14-publish-triggers-on-merge-and-tag.md) (hard-depends on this plan:
  it adds automatic triggers and the full protected-ref gate on top of this
  plan's already-scoped manual wiring);
  [22](22-transition-guide-rtd-migration.md)'s guide (conditional sweep —
  single owner, its content is 22's to edit).

## Affected components

`doc_hosting/registry/services.py` (both publish endpoints' pair
verification, the approval-boundary denial, the ①②③ route integration, the
removed claim/credential machinery per the inventory, the
credential-generation-stamp check at finalize),
`doc_hosting/server.py` (begin/finalize request authentication — the
`_require_project_secret` path replaced by the pair check),
`doc_hosting/registry/models.py` (`Project` secret-machinery removal **and
the `UploadSession` credential-generation-stamp field** — greenfield schema
change per the reset expectation below),
`doc_hosting/registry/admin.py` (rotation-field removal; adapters otherwise
already compliant — thin, per convention), `scripts/publish.py` (credential
settings + both request bodies retargeted),
**`.github/workflows/publish-docs.yaml`** (the minimal manual-dispatch
rewiring: environment-scoped pair + permitted-ref boundary; triggers
unchanged — verified filename), the **GitHub environment configuration**
(permitted-ref deployment protection — execution-time configuration
evidence), **`scripts/deploy.py`** (its `PROJECT_SECRET` generation and
printed setup guidance retarget to the new pair — a future execution-time
change recorded as plan instruction only),
**the integration fixture/suite**
([`tests/integration/conftest.py`](../tests/integration/conftest.py),
[`tests/integration/test_publish_flow.py`](../tests/integration/test_publish_flow.py)
— migrated per the Goal's item (iii)),
**the user-facing credential documentation** of the eleven documents
(Goal's item (i) — updated in the same landing state, source-synced with the
landed endpoints, publisher, CI environment, and management surfaces), and
`tests/unit/`.

## Data model change & development-reset expectation

Schema change (greenfield — normal schema changes land on fresh or manually
reset state; no history to convert): **removal** of the legacy per-project
secret machinery (`Project.secret_hash` and its accessors) **and addition**
of the `UploadSession` **credential-generation-stamp** field (a non-secret
marker; never stores credential material). The manual workflow's
environment configuration (permitted-ref boundary) is configuration
evidence, recorded with execution. No secret values exist to preserve (the
service is not deployed); no migration, backfill, or dual-credential
transition state is proposed or permitted. Legacy-begun pending sessions are
never backfilled into the new model.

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
- Fail closed on every new check: a missing/unknown binding, a missing CI
  secret, a presented legacy `project_secret`, a root whose request is
  pending/rejected/never-requested ⇒ reject at **both** begin and finalize;
  staff-only surfaces keep requiring staff *plus* the operation-level rule
  where D6 says so.
- Attribution must survive concurrent mutations (no cross-request identity
  leakage); no secrets in payloads; constant-time comparisons where tokens
  are compared (the existing `secrets.compare_digest` convention,
  [`server.py:142`](../doc_hosting/server.py)) — the CI-secret comparison
  follows it.
- Immutable audit: attribution fields append with the event, never update it.
- The removal diff must not appear in logs or audit payloads with secret
  values; hashed-at-rest posture for the binding's CI secret lives in
  [05](05-branch-tag-version-mapping.md)'s store.
- **The environment boundary is fail-closed from this plan's landing:** a
  GitHub environment with no matching permitted-ref rule exposes **no**
  secrets; the permitted-ref set is explicit and minimal (the protected
  publishing branch); the negative tests prove neither credential is
  obtainable from an outside ref, an unprotected-branch workflow, or a
  fork — **before** the cutover is considered operational.
- **The approval guarantee is never falsely claimed:** before this plan
  lands, the legacy claim route is the current verified behavior (06 is
  explicitly inert); the guarantee becomes true exactly at this plan's
  landing, and its acceptance owns the pending/rejected/never-requested
  negatives at route and service level plus the concurrency negatives.

## Rollback

Per standing rule 1 (fail-closed rollback — see [README](README.md)): this
plan installs **the credential cutover and the approval-boundary guard**, so
a bare revert is prohibited once landed — reverting would restore the
legacy `project_secret` as an accepted credential and claim-by-first-publish
while the publish routes remain available. A data reset **cannot** be the
protection: it does not remove a reverted open route or a reverted
legacy-credential acceptance from the API. The rollback is exactly one of:

- **(a) retain the guards:** revert only non-guard commits, keeping the
  pair enforcement, the legacy-secret rejection, the approval-boundary
  denial, and their negative tests in place; or
- **(b) stop the affected mutation routes first:** an explicit operator
  action disables the publish begin/finalize routes and the claim-mutation
  surfaces (or stops the service); then revert the defective non-guard
  commits; then **prove** with the negative tests that the routes are
  still stopped (no request is served on them) and that the plan's
  guards' negative cases hold while stopped — **the routes stay stopped
  until a fixed cutover is re-landed**; the revert never produces a state
  where the routes are re-enabled onto the legacy credential path (a
  state that "still rejects the legacy secret" after reverting the
  cutover would be self-contradictory — only option (a), retaining the
  guards, allows the routes to stay up).

**The mutation routes are never re-enabled onto the legacy publishing
path.** The negative tests are the **evidence** the old paths stayed closed,
never the protection itself. Partial rollback states never widen access.

## Testing plan

**Ordering note:** this plan **is** the single switch; every acceptance below
runs at its own landing against the state this plan creates. Pre-landing,
the legacy pair works (current posture) — no state exists where endpoints
reject the legacy secret while docs, the deploy helper, fixtures, or suites
still instruct it. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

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
- **Approval-boundary negatives (required — the CORE-CONF-2 guarantee):** a
  publish to a root whose registration request is **pending** → fails; to
  a root whose request was **rejected** → fails; to a **never-requested**
  root → fails — each at route **and** service level (a direct service call
  blocked identically), audited, with no project row, publication row, or
  storage write.
- **Approval concurrency (required, PostgreSQL CI):** two concurrent
  approvals for the same root → **exactly one succeeds**, no partial state
  (no duplicate project row, no partial membership), both outcomes audited;
  an approval racing a legacy claim attempt → **exactly one outcome** (the
  claim-lock serialization holds).
- **CI-claim prohibition (required):** no publish credential combination
  (bearer token, any binding's CI secret) can create a root — the publish
  path exposes no claim flow (nested or otherwise) to any publish
  credential.
- **Prevent-and-flag (required, route-integration — this plan's landing
  matrix):** ① attested repository ≠ stored binding (or binding not
  authorised for the project) → hard reject + flagged; ② ref fails the
  project's source-ref allow-rule → hard reject + flagged; ③
  source-mismatch replacement → prevented until a maintainer/staff approval
  ([07](07-operation-authorization-enforcement.md)'s action), which updates
  the approved provenance while the version keeps its identity and URL;
  same-source new commit → ordinary replacement; an approval never
  overrides ①②. These are **route-integration** tests:
  [05](05-branch-tag-version-mapping.md)'s helpers exercised through the
  begin/finalize endpoints.
- **Failed-finalize state (required):** a begin that passes and a finalize
  that fails the pair leaves the `UploadSession` **pending** (retryable
  until its existing expiry) with **no completed publication, no
  served-object membership recorded, no provenance update, and no
  credential bypass** — never assert "no session."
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
- **Environment-boundary negatives (required, at this plan's own landing —
  the cutover is not operational without them):** a `workflow_dispatch`
  from a **non-permitted ref**, a workflow file added on an **unprotected
  branch**, and a **fork** run each receive **neither** credential (run
  logs show zero secret availability).
- Unit (**the publish-path domain rewrite is removed**): a publish
  carrying a session domain **does not change the project's domain** (the
  mapped 1:1 replacement for
  [`test_finalize_applies_the_session_domain`](../tests/unit/test_uploads.py)
  asserts the negative); a staff-set domain persists through publishes;
  the project's domain changes only through the admin path per
  [07](07-operation-authorization-enforcement.md)'s design-gate row.
- **Removal completeness (required):** no code path reads `secret_hash` /
  `set_secret` / `check_secret` / `secret_claimed` / the rotation field after
  the cutover (full-inventory grep over `doc_hosting/`, `scripts/`,
  `.github/`); the publisher's request bodies carry the pair, not the legacy
  field; **and the extended grep (adversarial finding 11) —
  `project_secret|PROJECT_SECRET|project-secret` over `doc_hosting/`,
  `scripts/`, `tests/`, `docs/`, root `README.md`, and `.github/` — shows
  no uncategorized affirmative legacy instruction or generation surface**
  (allowed historical mentions — [39](39-legacy-registry-importer-stack-removal.md)'s
  legacy-importer description and explicitly-rejected mentions — are
  recorded with the output; `scripts/recover_deploy_env.py` and its tests
  are covered by this sweep).
- **Documentation-source comparison and bounded sweep (required, at this
  plan's landing):** every active credential example, setting name, and
  instruction in the eleven documents is compared against the landed
  endpoints, publisher, CI environment, and management surfaces, followed
  by a **bounded sweep** of the active product documentation (`docs/`, root
  `README.md`, `DESIGN.md`) for affirmative legacy
  authentication/claim/rotation instructions (`project_secret`,
  `PROJECT_SECRET`, `DOC_HOSTING_PROJECT_SECRET`, secret-rotation and
  claim-by-first-publish phrasing). Each remaining hit is either corrected
  in the same landing state or recorded as an allowed historical or
  explicitly-rejected mention ([39](39-legacy-registry-importer-stack-removal.md)'s
  legacy-importer description and the `_registry` reservation stay 39's
  scope). **If [22](22-transition-guide-rtd-migration.md)'s guide exists
  under `docs/how-to/` at this landing (its filename is 22's authoring
  decision), the sweep includes it and any stale active credential
  instruction is flagged for 22's same-landing update; an absent guide is
  recorded as such and never blocks this plan.** The sweep output is
  attached as evidence.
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
- **Integration-fixture migration (required, this plan's landing scope):**
  the migrated suite (Goal item (iii)) — approval-flow pre-claim per
  [06](06-project-registration-and-approval-flow.md), the new pair +
  approved source binding, the mapped new-pair equivalents with negative
  old-secret assertions, the safe non-reserved version label, and the
  explicit authorized enablement before serve assertions — passes.
- **Full unit + integration suites (required, at this plan's own landing):**
  `uv run pytest` green with the valid new pair against a deployment the
  environment provides (recorded); PostgreSQL CI for the
  concurrency-sensitive state machines.

## Acceptance criteria

- [ ] **Both publish endpoints authenticate exactly the deployment bearer
      token plus the attested binding's repository-scoped CI secret; the
      legacy `project_secret` is rejected at begin and at finalize** (the
      full negative matrix above passes at both endpoints); **every**
      legacy secret use — the endpoint request surface, the
      `_resolve_project_for_publication` and `_claim_root` checks, the
      finalize re-authentication/defensive branches, the admin rotation
      surface, the model field/accessors — is removed or replaced per the
      verified inventory (removal-completeness grep green).
- [ ] **The approval guarantee is live:** a publish to a pending,
      rejected, or never-requested root fails at route and service level,
      audited; **CI never creates roots** (no publish credential can create
      a root); two concurrent approvals → exactly one succeeds; an approval
      racing a legacy claim → exactly one outcome.
- [ ] **Existing-project authorization holds without the legacy secret:** a
      publish naming a binding not authorised for the target project is
      rejected at both endpoints; the old secret value is never consulted.
- [ ] **A failed finalize leaves the session pending** (retryable until
      expiry; never auto-deleted by the failure) with no publication, no
      membership, no provenance change; **a legacy-begun pending session
      (older or missing generation stamp) is rejected with a distinct,
      actionable error even when a newly valid pair is presented**, while a
      current-generation session with the valid pair finalizes (no backfill,
      no grandfathering).
- [ ] The ①②③ prevent-and-flag conditions behave as specified at the routes
      (①② hard rejects; ③ approval-gated with provenance update and version
      identity/URL preserved; same-source re-publish ordinary). **Each ①②③ rejection appends a durable audit event outside the
      rolled-back transaction** (post-rollback write, so the rejection is
      recorded even though the request transaction rolls back — the
      durable events are [21](21-maintainer-failure-notifications.md)'s
      consumed input; adversarial finding 8).
- [ ] **The publish-path domain rewrite is removed:** a publish carrying
      a session domain does not change the project's domain; a staff-set
      domain persists through publishes (the 1:1 mapped replacement for
      `test_finalize_applies_the_session_domain` passes as the negative).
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
- [ ] The eleven documents describe exactly the landed credential pair at
      **both** publish endpoints across all four surfaces — including the
      management pages' D6(c) binding-credential management replacing the
      removed rotation field; no page instructs the legacy pair as an
      accepted credential; the bounded sweep shows no uncategorized
      affirmative legacy instruction, **and its conditional guide clause is
      discharged** (guide present ⇒ flagged/stale-free through 22's
      same-landing update; guide absent ⇒ recorded, non-blocking); the
      documentation checks pass with their Vale-configuration prerequisite
      generated (or any network-blocked check recorded as blocked).
- [ ] `scripts/deploy.py`'s `PROJECT_SECRET` generation and printed setup
      guidance are retargeted to the new pair in the same landing (recorded
      run/evidence).
- [ ] The integration fixture migration is complete per item (iii) —
      approval-flow pre-claim, new pair + approved source binding,
      mapped-equivalent assertions with negative old-secret cases, safe
      version label, explicit enablement before serve — with coverage
      recorded per replaced test (no blanket skip/xfail); **and
      `scripts/recover_deploy_env.py` with its tests no longer generates
      or restores `PROJECT_SECRET`** (adversarial finding 11).
- [ ] The **extended removal-completeness grep** (`project_secret`,
      `PROJECT_SECRET`, `project-secret` over `doc_hosting/`, `scripts/`,
      `tests/`, `docs/`, root `README.md`, `.github/`) shows no
      uncategorized affirmative legacy instruction or generation surface
      after the cutover — allowed historical mentions recorded with the
      output.
- [ ] The full unit + integration suites pass with the new pair (recorded
      run) — all at this plan's own landing; **there is no doc-lag,
      fixture-lag, or credential-lag window**.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

D6's and D1's amended resolutions (linked); the cutover negative-matrix
output for **both** endpoints; the approval-boundary and concurrency
negatives (PostgreSQL CI output); the full-inventory removal grep output;
the environment-boundary negative run logs; the manual-dispatch recorded
run (build → publish → enable → serve); the documentation sweep output and
documentation-check results; the migrated integration suite's recorded run;
audit samples per operation class.
