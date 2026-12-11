# Plan 01 — Serving publication gating and version enablement

## Status

Proposed — not implemented.

**Plan type:** Engineering. **Lineage:** kept plan 01 (amended in the
updated-requirements replan; no renumbering).

## Traceability

**Requirements (updated):** CORE-FUNC-1 (serving half — the serving gate),
CORE-CONF-5, CORE-REL-1, CORE-REL-2; supports CORE-FUNC-2/4/6,
CORE-CONF-13a (the version-level disable its redirect case builds on),
CORE-PERF-3 (the timed enablement step), CORE-REL-4 (the version-level
toggle capability the admin-forced sequence composes), HV-CONF-3a1 (the
pin protection joining its toggle).

**Legacy IDs:** SV-1 (serving caveat), SC-2, RK-1, RC-2, GD-3 — historical
cross-reference only (the old assessment basis is a deleted working-tree
file; state at git `133a78f`). Owner of the canonical
Publication-to-Served-Object Contract (v4), restated verbatim by
[02](02-atomic-publication-content-switch.md).

## Background & evidence

- SV-1 caveat: "it does not check that the requested version or object belongs
  to a completed, enabled publication. A matching object under a claimed root
  can be served directly." Verified: the catch-all
  ([`server.py:310–337`](../doc_hosting/server.py)) resolves redirects, matches
  the longest registered root (`match_project_for_path`,
  [`services.py:1954–1971`](../doc_hosting/registry/services.py)), parses the
  layout (`parse_serving_url`, `:1974–2007`) and fetches the object — no
  publication-state check exists anywhere in that path.
- SC-2: "`Publication` has no enabled flag"
  ([`models.py:75–98`](../doc_hosting/registry/models.py) — `project`,
  `language`, `version`, `commit_hash`, `registered_at` only). "Deleting its
  metadata row is not a reversible disable mechanism—and serving does not
  require that row."
- RK-1: "Publication metadata is not a serving gate. A future 'disable
  version' control would be ineffective unless the serving path also enforces
  it."
- `Publication` stores no manifest today (`models.py:75–98`); the verified
  manifest lives only on the completed `UploadSession`
  ([`models.py:101–148`](../doc_hosting/registry/models.py), `manifest`
  `:131`), so a publication cannot know which keys are its members.

## Decision gates

None. This plan is the enforcement foundation the rest of the set builds on.
It consumes decided lifecycle policy where noted: [D2](decisions/D2-versioning-schema-and-precedence.md)
rule 1 (new versions start **disabled**) sets the flag's default, and
[D3](decisions/D3-latest-stable-definition.md)'s pin protection joins the
toggle once marker storage exists (via
[09](09-default-version-marker-redirects-and-root-redirect.md)) — both consumed, not
re-decided, here.

## Goal & bounded outcome

Serving derives eligibility exclusively from the contract below: the catch-all
serves an object only when its key is a member of the served-object set of a
completed, enabled Publication, and a reversible `enabled` flag (per
publication) toggles a version's visibility through the same gate. Moves carry
membership for member keys only. Landing this plan closes SV-1's caveat, SC-2,
and RK-1 with observable serving behavior.

**Publication-to-Served-Object Contract (v4 — canonical text, owned here):**

> An object served for project P at P's current live prefix is eligible **only** if its key is a member of the served-object set of a completed, enabled Publication of P. Membership is established exclusively by:
> (a) **Finalize path** — at finalize, the verified manifest of the completed UploadSession for that (project, language, version) is recorded as the publication's served-object membership;
> (b) **Move path** — a switched or completed PathMigration/LayoutChange carries membership through its `key_mapping` for source keys that were already members (moves **preserve** membership; they never **confer** it on copied stray keys). Membership transfers in the move's **switch** transaction: serving moves to the new root/prefix at the `switched` state, while the old-key delete phase can still fail or stay resumable.
> **There is no bootstrap, import, provenance-matching, or attestation channel.** The project is not deployed; pre-gate development data is reset or discarded by explicit developer action, never migrated. Serving never derives eligibility from object existence under a prefix.

Post-D6 note on the exclusion clause: "attestation channel" governs
**served-object membership** only. D6's self-reported attestation (publish-time
provenance recorded as claims, not cryptographic proof) confers no membership
and does not interact with this contract.

## Scope

1. **Membership recording at finalize** — when `finalize_upload`
   ([`services.py:477–574`](../doc_hosting/registry/services.py)) registers the
   publication, record the session's verified manifest as the publication's
   served-object membership. Engineering options (none pre-chosen): manifest
   copied onto the `Publication` row vs. related served-object rows keyed by
   (publication, object key).
2. **Reversible `enabled` flag on `Publication`** — new rows default
   **disabled**: every newly created version starts non-public and enabling
   is an explicit maintainer/staff action (D2 rule 1), with the single
   approved-stream-successor exception of D2 rule 3 (the succession motion
   itself is [16](16-superseded-version-auto-disable.md)'s scope); toggle
   through a service function in `registry/services.py` (per project
   convention: business rules live there, enforced identically from API and
   admin) with a thin `admin.py` adapter, each toggle appending an
   `AuditEvent` (`record_audit`, [`services.py:90–99`](../doc_hosting/registry/services.py)).
   Once D3's marker storage lands (via
   [09](09-default-version-marker-redirects-and-root-redirect.md)/
   [03](03-project-ownership-and-maintainer-model.md)),
   the toggle also enforces D3's pin protection: any action that would make a
   pinned version non-public fails with a clearly-stated prevention ("clear
   or reassign the marker first"); until then no pins exist and the check is
   inert.
3. **Membership-preserving moves** — `run_root_migration`
   (`:1769–1906`) and `run_layout_change` (`:1280–1377`) copy *all* keys under
   the old root/prefix; this plan extends the recorded `key_mapping` so
   membership travels with source keys that were members, building on the
   existing lineage machinery (`_publication_lineage_keys`,
   `:1010–1037`). Copied stray keys (never members) gain nothing.
4. **Serving enforcement** — the catch-all
   ([`server.py:310–337`](../doc_hosting/server.py)) checks membership + the
   publication's `enabled` state before returning an object; non-members get
   404. The versions API (`server.py:284–302`,
   `grouped_versions` `:577–595`) reports only enabled publications.
5. **Trust boundary (stated explicitly):** bucket writes occur only via
   presigned per-session exact-key PUT URLs issued in `begin_upload`
   ([`services.py:315–407`](../doc_hosting/registry/services.py), presign at
   `:389–399`), and finalize verifies every object's existence, size, and
   SHA-256 (`_verify_upload_object`, `:410–452`) before registering anything —
   the finalize-time byte verification is the integrity boundary **for what
   a session declares**. Optional per-request content re-validation against
   the stored digests is flagged as an un-pre-chosen engineering option (a
   **design gate, recorded**, whose latency cost interacts with
   [D5](decisions/D5-rapid-serving-latency-target.md)); this plan does not
   pre-choose it. **Coordination:** the stored finalize-time digests this
   plan records are what
   [29](29-serving-integrity-reconciliation.md)'s reconciliation later
   checks the served objects against.
   **Known residual until [02](02-atomic-publication-content-switch.md):**
   presigned PUTs write to the *live* key space (`{key_prefix}/{path}`), and
   a *later* pending or failed session for the same (language, version)
   receives presigned URLs for the **same live keys**. It can therefore
   overwrite a current **member** key, and because membership is keyed by
   object key (not by digest), the overwritten key still serves — now the
   failed build's bytes. This is exactly the documented RK-2 sequence — the
   earlier local experiment recorded as `HA_PRODUCTION_ASSESSMENT.md:33–38`
   (deleted working-tree file; state at git `133a78f`, re-anchored per A19),
   it is **not detected or prevented by this plan**, and it is closed by
   02's staging prefixes. This plan's acceptance therefore covers
   previously-non-member leftover keys only; the overwritten-member case
   belongs to 02's acceptance.

## Non-goals

- Atomic content switching and staging prefixes — [02](02-atomic-publication-content-switch.md).
- No historical migration, backfill, provenance-matching, or attestation flow
  (contract exclusion clause; see the reset expectation below).
- Default-version redirects ([09](09-default-version-marker-redirects-and-root-redirect.md)),
  banner behavior ([12](12-non-default-version-banner.md)), or switcher
  content ([11](11-reader-version-switcher.md)).
- Superseded-version auto-disable *policy* ([16](16-superseded-version-auto-disable.md))
  — this plan provides the `enabled` flag that plan drives.
- The opaque internal upload namespace for unsafe source names —
  [04](04-versioning-schema-and-ordering.md) (this plan's membership rule is
  key-based and namespace-agnostic; it gates whatever keys finalize records).

## Proposed approach

Add the membership record and `enabled` field to `Publication`, record
membership inside `finalize_upload`'s existing transaction (membership and the
publication row commit together, so no state exists where a publication serves
without membership), extend the two move state machines' switch transactions
to remap membership for member source keys, and add the serving-path gate as a
control-plane lookup before `_fetch_object`
([`server.py:154–165`](../doc_hosting/server.py)). Serving gate storage shape
(rows vs. JSON-on-row) is an engineering option to settle at review; both must
satisfy every acceptance criterion below.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** none — this plan is a root of the
  set.
- Ordering note: this plan has no prerequisites. Its publish-exercising tests
  are **state-aware pre/post-[08](08-minimal-publish-credential-cutover.md)**:
  before plan 08 the publication path works under the current legacy
  credential pair, after it under the cutover pair; the recorded run states
  which applied. No coupled-landing mechanism of any kind exists
  (the [README](README.md) ordering contract).
- Coordination (soft): with [02](02-atomic-publication-content-switch.md) (the
  switch must flip the same membership record), with
  [09](09-default-version-marker-redirects-and-root-redirect.md) (its redirect target must
  resolve to an enabled+completed publication per this contract; D3's pin
  protection also joins this plan's enable/disable toggle once 09's marker
  storage lands), with
  [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md) (its regression
  charter documents the pre/post-01 move-serving difference), with
  [29](29-serving-integrity-reconciliation.md) (its reconciliation consumes
  the stored digests this plan records — the per-request re-validation option
  above stays un-pre-chosen either way).

## Affected components

`doc_hosting/registry/models.py` (`Publication`), `doc_hosting/registry/services.py`
(`finalize_upload`, move state machines, new toggle function, serving-gate
helper), `doc_hosting/server.py` (catch-all gate, versions API filter),
`doc_hosting/registry/admin.py` (thin enable/disable adapter),
`tests/unit/` (serving, uploads, moves).

## Data model change & development-reset expectation

Schema change: new membership representation and `Publication.enabled` field.
There is no data to convert — the service is not deployed, the flag applies to
new rows only, and no backfill is proposed or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Fail closed: no membership or a disabled publication → 404, never a silent
  allow. A stray key under a claimed root is indistinguishable from absent to
  a reader.
- Finalize-time byte verification (existence/size/SHA-256,
  `_verify_upload_object:410–452`) is the integrity boundary for what a
  session declares; presigned URLs are exact-key and checksum-bound, so no
  session can write keys its manifest did not declare. **Bounded claim:** a
  *different* session for the same (language, version) can still overwrite a
  current member key with its own declared bytes (the RK-2 residual above) —
  01 does not claim protection against that until 02 lands.
- Audit every enable/disable toggle; no secrets in audit payloads (existing
  `record_audit` convention).
- Serving must not leak which check failed (404 for all non-member cases; the
  internal S3 key never appears in public responses — existing convention at
  `server.py:335`).

## Rollback

Per standing rule 1 (fail-closed rollback — see [README](README.md)): this
plan installs a **serving guard**, so a bare revert is not the rollback once
dependent plans
([16](16-superseded-version-auto-disable.md)/
[09](09-default-version-marker-redirects-and-root-redirect.md)/
[12](12-non-default-version-banner.md)/
[11](11-reader-version-switcher.md)) have landed — reverting would restore
**ungated serving**. The rollback is exactly one of: **(a) retain the
guard** — revert only non-guard commits; the serving gate, the `enabled`
flag, and their negative tests stay in place; or **(b) stop the serving
routes first** (explicit operator action: disable the catch-all or stop the
service), revert, and **prove** with this plan's negative tests that a
disabled version still 404s and a non-member key still 404s before
re-enabling. The manual development reset (above) may dispose of disposable
development data but is **never the protection** — it cannot remove a
reverted open route. Partial rollback states never widen access: a disabled
version still 404s at every intermediate step.

## Testing plan

**Ordering note (state-aware):** the publish-then-serve and fixture-rework
tests exercise the publication path under whichever credential model is live
at execution — before [08](08-minimal-publish-credential-cutover.md) the
legacy pair, after it the cutover pair; the recorded run states which applied.
No coupled-landing mechanism of any kind exists (the
[README](README.md) ordering contract).

- Unit: fresh publish then every manifest key serves **after explicit
  enablement** (D2 rule 1: new versions start disabled); key absent from all
  served-object sets → 404; superseded-build leftover key (a **previously
  non-member** key uploaded under the live prefix by a later, failed session)
  not in the current manifest → 404; disabled version → 404 while a sibling
  version still serves; moved member key serves at its new path; moved stray
  key (copied by the move, never a member) → 404.
- Unit (switched-state move semantics): a moved **member** key serves at its
  new path while the move is in the `switched` state — before the delete
  phase completes (the delete phase can fail or stay resumable;
  `services.py:1878–1906`), matching contract clause (b).
- Unit: enable→disable→enable round trip is reversible with the audit trail
  asserting one event per mutation; the versions API hides disabled versions.
- Extend `tests/unit/test_root_migration.py` and the layout-change tests for
  the membership-preserving move cases (see
  [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)'s charter).
- **Existing-fixture rework (scoped, intent-preserving):** tests that place
  objects under a root **outside** any published manifest and expect them to
  serve fail once this plan lands — verified examples:
  [`tests/unit/test_serving.py:13–50`](../tests/unit/test_serving.py)
  (`usage/index.html` and `_static/style.css` uploaded directly against an
  `index.html`-only `register_build`) and the `project` fixture
  ([`tests/unit/conftest.py:259–270`](../tests/unit/conftest.py), which
  uploads `usage/index.html` at `:269` outside the manifest). Rework
  publishes those objects in the fixture's manifest (making them members)
  so each test keeps asserting its original behavior; **assertions are not
  deleted or weakened to force passes** — every change is recorded.
  Reworked fixtures also **enable** the publication explicitly (D2 rule 1:
  new versions start disabled), preserving each test's original serving
  assertion.
- Run `uv run pytest tests/unit` (mocked S3/SQLite fallback) and CI
  (`test.yaml`, PostgreSQL service) for the concurrency-sensitive paths.

## Acceptance criteria

- [ ] A fresh publish's every manifest path serves **once the version is
      enabled**; a key absent from every served-object set returns 404.
- [ ] A superseded build's leftover key — a **previously non-member** key
      uploaded under the live prefix by a later, failed session — returns
      404 while the current build's member keys serve. (An **overwritten
      member key** is explicitly *not* claimed fixed here: it is the
      documented RK-2 residual until 02 lands — see the trust-boundary note;
      its acceptance case belongs to 02.)
- [ ] A disabled version returns 404 while a sibling enabled version of the
      same project serves.
- [ ] A moved member key serves at its new path; a moved stray key returns
      404. A moved member **also serves while the move is in the `switched`
      state, before the delete phase completes** (contract clause (b)).
- [ ] Enable/disable is reversible, audited per mutation, and reflected by the
      versions API immediately for new publications.
- [ ] New publications start disabled (D2 rule 1); an explicit maintainer/
      staff enable makes them servable. (The approved-stream-successor
      auto-enable is [16](16-superseded-version-auto-disable.md)'s scope, per
      D2 rule 3.)
- [ ] At this plan's own landing, no pins can exist (D3's marker storage
      does not exist yet), so the toggle has no pin-protection check to
      assert — the **pin-protection wiring of this toggle is
      [09](09-default-version-marker-redirects-and-root-redirect.md)'s own
      acceptance** (it lands with marker storage and asserts the negative
      against this plan's toggle there; a forward pointer, never an
      assertion of this plan's landing).
- [ ] Fixture rework is intent-preserving: every reworked test still asserts
      its original observable behavior, with changes recorded.
- [ ] `uv run pytest` is green; no plan in this set's contract text changed
      during implementation.

## Validation evidence to attach on execution

CI run link with the new unit tests passing; the review decision recording
which membership storage option was chosen and why; a before/after table of
the observable 404/serves cases above.
