# Plan 04 — Versioning schema and ordering

## Status

Proposed — not implemented. Aligned with
[D2](decisions/D2-versioning-schema-and-precedence.md) (DECIDED — not
implemented, amended per the updated-requirements precedence — revision
pending owner approval).

**Plan type:** Engineering. **Lineage:** formerly plan 08 (renumbered and
amended in the updated-requirements replan; the versioning-schema scope is
unchanged in kind).

## Traceability

**Requirements (updated):** CORE-CONF-4/6/7, CORE-FUNC-6, HV-CONF-1,
HV-CONF-3, HV-FUNC-3; supports CORE-PERF-3 (the timed admission step).

**Register:** A3 (the `latest` pin + G1 fallback consumption), A16
(the total standalone ordering this plan's helper implements).

**Legacy IDs:** SV-5, RC-3 (part) — historical cross-reference only (the old
assessment basis is a deleted working-tree file; state at git `133a78f`).

## Background & evidence

- SV-5 (Missing): "Versions are accepted and stored as URL-safe labels; the
  layout flags control whether a version appears in the URL, not a
  configurable schema, ordering, or selection rule"
  ([`models.py:34–49,75–92`](../doc_hosting/registry/models.py);
  [`publish.py:64–68`](../scripts/publish.py)). Verified: `Publication.version`
  is a plain `CharField` ([`models.py:82`](../doc_hosting/registry/models.py));
  `grouped_versions` ([`services.py:577–595`](../doc_hosting/registry/services.py))
  groups by label in registration order and imposes no precedence.
- The versions API returns groups in that same registration order
  ([`server.py:284–302`](../doc_hosting/server.py) → `grouped_versions`), so
  consumers cannot rely on any schema or ordering today.
- Upload keys are derived from the version label today:
  `_publication_key_prefix`
  ([`services.py:303–314`](../doc_hosting/registry/services.py)) builds the
  prefix from `version`, and `begin_upload` presigns exact keys under it
  (`:389–399`); the publish handler additionally rejects non-slug versions
  with 422 before `begin_upload` runs
  ([`server.py:223–225`](../doc_hosting/server.py)).

## Decision gates

[D2](decisions/D2-versioning-schema-and-precedence.md) — DECIDED — not
implemented, **amended per the updated-requirements precedence** (revision
pending owner approval). It fixes: the acceptance/grammar rule (any
branch/tag source ref accepted subject to the project's optional source-ref
allow-rule — [05](05-branch-tag-version-mapping.md)'s detail; the default
version name is the **source constant** stored verbatim; numeric release
grammar is exactly three numeric parts with optional leading `v`; two-part
and prerelease-style labels are standalone); the precedence function and
enablement lifecycle (rules 1–8, consumed with
[01](01-serving-publication-gating-and-version-enablement.md) and
[16](16-superseded-version-auto-disable.md)); the **effective-name rule**
(an alias, when present, fully replaces the source constant for parsing and
classification — in both directions); the amended `latest` clause per
CORE-CONF/HV-CONF-1 — `latest` is **maintainer-selected** (a `latest` pin,
the same storage/reassignment pattern as `stable`), and **when unset
(design gate G1, proposed):** `latest` falls back to the computed highest
public numeric release (prereleases/standalone labels ineligible); and the
amended rule 2 consent boundary (design gate G3, proposed): a project may
opt in — via a **dedicated per-project automation-approval setting**
(default **off**) — to configured-rule-based stream approval for new majors;
**merely creating a regex rule does not consent**. This plan consumes all of
these, re-deciding nothing.

## Goal & bounded outcome

Version metadata, ordering, and **effective-name serving** per D2-as-amended:
publications carry the D2-decided schema/acceptance metadata, `begin_upload`
enforces D2's acceptance rule at publish time, a single ordering helper
(implementing D2's precedence function) becomes the only source of version
order — used by the versions API (and available to
[05](05-branch-tag-version-mapping.md) and
[16](16-superseded-version-auto-disable.md)) — and the serving path resolves
version URLs through D2's **effective-name rule**: an aliased version's
**alias URL serves** its content while its original **constant URL stops
serving** (404). Bounded and observable: the versions API's output order
becomes D2-defined and stable; the alias/constant serving behavior is
directly testable; non-conforming labels are handled exactly as D2 specifies.
**Field ownership (shared contract, cycle-free):** this plan owns the **raw
source field** (the verbatim source ref recorded as opaque metadata) and the
opaque-namespace source-prefix invariant;
[05](05-branch-tag-version-mapping.md) **adds** the attestation/binding
envelope to the same record (it never re-records the raw field);
[07](07-operation-authorization-enforcement.md) enforces against those
stores.

## Scope

1. Metadata: store what D2's decided rule needs — the **verbatim source
   constant**, the optional **custom alias** (storage shape is a D2-deferred
   engineering detail), and the parsed classification of the **effective
   name** (numeric stream/major/minor.patch vs. standalone label). Exact
   storage shape (columns vs. a parsed-key field) is an engineering option
   settled at review.
2. Acceptance at `begin_upload`
   ([`services.py:315–407`](../doc_hosting/registry/services.py)) per D2's
   clause (c): non-conforming labels are **admitted, never rejected at
   publish**; acceptance is constrained only by the project's optional
   source-ref allow-rule ([05](05-branch-tag-version-mapping.md)). Label
   constraints bind at **enablement**, not acceptance: an unsafe source name
   (e.g. containing `/`) or a source named exactly `default`/`stable`/
   `latest` is stored but **cannot be enabled until given a safe custom
   alias**; a publish introducing a second schema into a major line is
   **stored but blocked from enablement** until a maintainer resolves the
   line to a single schema (resolution uses existing manual disables; **no
   data-deletion capability is promised or implied**); a publish whose
   constant collides with an existing serving alias is **stored non-public
   pending resolution**. **API-layer admission (required for this to be
   reachable):** the publish handler currently rejects `/` in `body.version`
   with 422 ([`server.py:223–225`](../doc_hosting/server.py)) **before**
   `begin_upload` runs — that rejection is replaced by a **two-field
   separation**: the **verbatim source ref** (opaque recorded metadata —
   never URL-interpolated, never key-interpolated, never served) is admitted
   per D2; the **servable label** (a validated slug — the safe constant or an
   alias) is the only value URLs and keys may use. An unsafe source name
   stores with **no servable URL** (fail-closed: any derived path 404s) until
   a safe alias exists — **no blanket path permissiveness is added**: the
   label field keeps the existing slug validation, and path-traversal inputs
   stay rejected. `scripts/publish.py`'s `--version` maps to the
   **servable-label** field — **label selection only, never to the
   source-ref field**: this plan owns the **raw source field** and records
   the submitted source ref into it **verbatim** (the
   attestation/binding envelope is
   [05](05-branch-tag-version-mapping.md)'s later addition to the same
   record — it never re-records this field), so an override **distinct from
   the source ref** selects the label while the raw field stays the exact
   submitted ref — never mislabeled (exact request/CLI field names and the
   `_coerce_version` helper's placement are engineering details settled at
   review; the *separation* itself is D2's decided policy).
3. **Opaque internal upload identity for unsafe sources (this plan owns the
   identity's allocation properties; the concrete representation is
   engineering-deferred):** a
   publish whose source ref has **no servable label** still needs
   manifest-specific presigned keys at `begin_upload` and stored objects at
   finalize — but the verbatim ref may enter **no** storage key. This plan
   assigns the identity separation at the verified boundary
   (`_publication_key_prefix`, `services.py:303–314`): when no servable
   label exists, the session's keys derive from an **opaque internal
   identity** for the version (collision-resistant, unique per
   project/version, **not** derived from the unsafe ref and **never**
   interpolated into a public path or URL — a safe opaque ID/generation;
   **no encoding scheme is pre-selected** — the representation is settled
   at engineering review). **The identity's keys allocate inside
   [02](02-atomic-publication-content-switch.md)'s staging namespace
   layout** (hard dependency below): 02 owns the single staging prefix
   scheme — this plan does **not** operate a second, conflicting prefix
   scheme of its own. Finalize records
   [01](01-serving-publication-gating-and-version-enablement.md)'s
   membership over those keys exactly as for any publication (the contract
   is key-based, not URL-shape-based); serving never resolves them while no
   safe alias exists (no public URL exists to resolve); and a later safe
   alias + enablement routes to the **same stored objects with no S3
   moves** — the alias changes resolution metadata only (consistent with
   01's key-based membership and [02](02-atomic-publication-content-switch.md)'s
   pointer model, under which live keys are already non-URL-derived).
4. One ordering function in `registry/services.py` implementing D2's
   precedence over effective names: numeric ordering of releases;
   **equal-rank separate versions** (`1.4.2` vs `v1.4.2`) compare equal with
   no mutual supersede; standalone labels never cross-supersede; `latest`
   resolution consumes **D2-as-amended**: the maintainer-set `latest` pin
   when set (M2), else the computed **highest public numeric release**
   (prereleases and standalone labels ineligible — gate G1's proposed
   fallback), and the helper **exposes both the computed value and the
   effective (pin-aware) value** so consumers never re-derive either; the
   recorded most-recently-enabled tie-break is unreachable in a valid state.
   `grouped_versions` and the versions API consume it. **The helper also
   implements the total standalone ordering — lexicographic (bytewise
   ascending) by effective name** — D2's resolved standalone-label display
   ordering and the criterion design gate G2's default fallback consumes.
   There is exactly **one** ordering implementation: [09](09-default-version-marker-redirects-and-root-redirect.md)'s
   default-resolution standalone fallback consumes **this helper** (never a
   second implementation), and this plan's tests prove the helper's
   determinism and totality over arbitrary standalone-label sets (effective
   names are unique per project per D2's collision rules, so the bytewise
   order has no ties; no recency, publish-order, or enable-order input exists
   anywhere in the comparison).
5. **Alias lifecycle (policy per D2; storage and confirmation UX deferred):**
   one custom alias per version, unique per project across sources; the alias
   **replaces** the constant in the serving URL (the original constant URL
   **stops serving** while aliased); aliases are **added or deleted, never
   moved** — a deletion makes the source version **non-public automatically**
   (blocked with the clearly-stated prevention when a D3 pin protects it —
   that pin case is [09](09-default-version-marker-redirects-and-root-redirect.md)'s landing
   criterion) and a deletion on a stream head counts as a **manual
   head-disable**, suspension included
   ([16](16-superseded-version-auto-disable.md)'s landing criterion); adding
   an alias **never enables** its target; alias visibility **inherits the
   target's**; adding a **numeric alias to an already-public** version
   requires **showing affected releases and explicit confirmation** before
   the effects apply; assigning an alias colliding with an existing serving
   name or constant is **rejected** ("serving name" scoping is a D2-deferred
   design detail). **Alias add/delete tier: maintainers of the project +
   staff, via [07](07-operation-authorization-enforcement.md)'s operation
   table (M8; the mutation joins the table at its own landing, fail-closed
   when identity cannot be resolved).**
6. `parse_serving_url` **gains** the effective-name resolution named in the
   Proposed approach (that serving change **is** this plan's scope); the
   **layout-flags machinery** (dimension enablement, segment order) is
   untouched — ordering itself is metadata/API-level only.

## Non-goals

- Choosing the grammar or precedence — D2's.
- Branch/tag → version *mapping* — [05](05-branch-tag-version-mapping.md);
  superseded auto-disable — [16](16-superseded-version-auto-disable.md).
- Marker (`stable`/`latest`/`default`) persistence and target resolution —
  [09](09-default-version-marker-redirects-and-root-redirect.md)'s (this plan supplies only
  the ordering helper and the effective-name mapping it consumes — including
  the computed/effective `latest` values 09's chain reads).
- Any change to the **layout-flags machinery** (dimension enablement, segment
  order — orthogonal and unchanged, D4's orthogonality note stands). D2's
  effective-name **serving resolution** (alias URL serves, shadowed constant
  URL stops serving) **is** this plan's scope.
- Migrating existing version labels — none exist to migrate (fresh state; see
  below).
- The staging namespace **layout** itself —
  [02](02-atomic-publication-content-switch.md)'s (this plan integrates its
  opaque identity keys into that layout by hard dependency; it owns only the
  identity's allocation properties — one prefix scheme, never two).

## Proposed approach

Consume D2-as-amended's output; the open engineering choices are the
metadata's storage shape (columns vs. a parsed-key field), the alias store's
representation, and the opaque internal identity's representation (all
D2-deferred details), settled at review against D2's grammar. The ordering
helper is pure and unit-testable in isolation. The **serving-path boundary
is named precisely**: `parse_serving_url`
([`services.py:1974–2007`](../doc_hosting/registry/services.py)) resolves the
URL's version segment through the effective-name mapping — an alias segment
resolves to its owning version; a constant segment resolves **only when no
alias shadows it** (an aliased constant stops serving: fail-closed 404, never
a silent fallback). Alias management (add/delete) lands as service functions
in `registry/services.py` with thin dashboard adapters (project convention),
joining [07](07-operation-authorization-enforcement.md)'s operation table
per its standing rule.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** D2, 01, 02, 03 — the schema policy; the membership contract and `enabled` state its finalize/tests use; the staging namespace its opaque keys allocate into; and 03's membership model, which the alias tier's maintainers-of-the-project check enforces against (the tier check cannot exist before membership does).
- Ordering note: prerequisites D2/01/02 complete first; its publish-exercising
  landing tests are **state-aware pre/post-[08](08-minimal-publish-credential-cutover.md)**
  (before plan 08 the legacy pair, after it the cutover pair), and the
  recorded run states which applied. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).
- Coordination (soft): [12](12-non-default-version-banner.md) (its banner
  links via this plan's effective-name mapping);
  [05](05-branch-tag-version-mapping.md) and
  [16](16-superseded-version-auto-disable.md) import the same helper
  (never re-implement precedence; 05 hard-depends on this plan and **adds**
  the attestation/binding envelope to this plan's raw source field — this
  plan's tests never require 05's provenance, binding, or any CI record);
  [09](09-default-version-marker-redirects-and-root-redirect.md) (pin protection on alias
  deletion is its landing criterion, evaluated against its marker storage;
  its default-resolution standalone fallback consumes exactly this plan's
  total standalone ordering — never a second implementation);
  [07](07-operation-authorization-enforcement.md) (alias add/delete joins
  its operation table per the standing rule).

## Affected components

`doc_hosting/registry/models.py` (`Publication` metadata + alias store +
the opaque internal identity representation), `doc_hosting/registry/services.py`
(acceptance in `begin_upload`, the opaque upload-namespace allocation at the
`_publication_key_prefix` boundary, ordering helper, `grouped_versions`,
**effective-name resolution in `parse_serving_url`**, alias add/delete
service functions), `doc_hosting/registry/admin.py` (thin alias-management
adapter), `doc_hosting/server.py` (**handler-code change in scope**: the
publish handler's `_validate_slug(body.version)` 422 rejection
([`server.py:223–225`](../doc_hosting/server.py)) is replaced by the
verbatim-source-ref / servable-label separation named in Scope item 2;
serving handlers stay code-unchanged — ordering and effective-name resolution
come from services — while their **serving behavior** changes: shadowed
constant URLs 404), `scripts/publish.py` (`--version` maps to the
**servable-label** field only — the separation's exact request/CLI field
names are engineering-settled; option-dependent), `tests/unit/` (schema,
ordering, **serving**, API admission, opaque-namespace uploads).

## Data model change & development-reset expectation

Schema change: D2-driven metadata on `Publication`, the alias store, and the
opaque internal identity representation. Fresh state; no existing labels to
convert and no backfill proposed or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Acceptance enforcement is fail-closed for the source-ref allow-rule (reject
  at publish, never silently coerce); label constraints bind at **enablement
  only** (D2 — admission is deliberately permissive).
- **No blanket path permissiveness:** the two-field separation admits the
  verbatim source ref as **opaque metadata only** — it is never
  URL-interpolated, never key-interpolated, never served; the servable-label
  field keeps the existing slug validation and path-traversal inputs stay
  rejected. An unsafe-named version has **no servable URL** until it holds a
  safe alias (fail-closed 404 for any derived path).
- **The opaque internal identity is unguessable and collision-resistant**;
  it is derived **from nothing the caller controls verbatim** (the unsafe
  ref is never a key ingredient in any readable form), so stored keys for
  unsafe sources are not enumerable or collidable across projects/versions.
  The concrete generation scheme is engineering-deferred; the properties
  (opaque, collision-resistant, path-isolated, never public-path
  interpolated) are not optional.
- **Effective-name serving is fail-closed:** a shadowed constant URL 404s
  (serving never falls back to the constant while an alias owns the version);
  an unknown alias 404s. No serving path leaks which name form failed.
- The ordering helper must be total (defined for every storable label per
  D2's unordered-pair handling — including the bytewise standalone order
  over unique effective names) so serving/API code never branches on an
  undefined comparison.
- Reader-facing behavior changes are exactly the alias effective-name serving
  and the API ordering; no secrets involved.

## Rollback

Revert the commits; reset development state per the expectation above.
**Coherent-safety note (standing rule 1):** reverting restores serving of
**shadowed constant URLs for enabled versions** — their own already-public
content, so no authorization boundary is crossed (a disabled version's
constant URL still 404s via
[01](01-serving-publication-gating-and-version-enablement.md)'s gate) — but
it **is** a D2 policy regression (the constant URL should stop serving while
aliased): where that regression is unacceptable, reset the development state
per the expectation above instead of a bare revert. The **acceptance-side
guards** (allow-rule rejection, unsafe-ref isolation in the opaque
namespace, traversal rejection) are guards in standing-rule-1's sense: a
rollback that removed them while [07](07-operation-authorization-enforcement.md)'s
enforcement depends on them follows rule 1 — retain the guard commits, or
stop the publish routes first and prove with the negative tests that
unsafe/traversal input is still isolated and rejected. Alias/binding stores
are disposable under the greenfield manual reset — never automatic deletion.

## Testing plan

**Ordering note (state-aware):** the API-admission, opaque-identity
full-flow, and serving tests exercise the publication path under whichever
credential model is live at execution — before
[08](08-minimal-publish-credential-cutover.md) the legacy pair, after it the
cutover pair; the recorded run states which applied. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering
contract).

- Unit: any branch/tag source ref is admitted at `begin_upload` (D2 clause
  (c)) subject only to the optional source-ref allow-rule; non-conforming
  labels are stored, never rejected.
- Unit (**API admission**): a publish whose source ref contains `/` (or other
  URL-unsafe characters) is **admitted as a verbatim source ref** (the old
  422 path is gone for it) and the version is **stored, non-public, with no
  servable URL** — any derived serving path 404s (fail-closed);
  path-traversal input in the *servable-label* field is still rejected; the
  verbatim ref never appears in a URL, key, or served response.
- Unit (**opaque upload namespace — full flow**): for such an unsafe-source
  publish, `begin_upload` issues presigned URLs whose keys (a) are inside the
  opaque internal namespace, (b) contain no substring of the unsafe ref, and
  (c) are unique per (project, version); the upload and finalize complete
  (presign → PUT → finalize) and the version is recorded **non-public**;
  serving every guessed path 404s. **Later transition (same test or its
  sibling):** assign a safe custom alias, enable the version, and the alias
  URL serves the **same stored objects** (no S3 move — the object keys are
  unchanged); the enablement goes through the state applicable at execution
  (post-01: membership-gated; recorded either way).
- Unit: enablement constraints — an unsafe-named or reserved-named
  (`default`/`stable`/`latest`) version cannot be enabled until given a safe
  custom alias; a second-schema publish in a major line is stored but blocked
  from enablement until maintainer resolution; a constant colliding with an
  existing serving alias is stored non-public pending resolution.
- Unit (**`--version` is label selection only**): a publish with a CLI
  override **distinct from its source ref** records the verbatim ref in this
  plan's **raw source field** (never the override — the raw field is never
  mislabeled) while the override selects only the servable label; the label
  passes through the same admission rules (an unsafe/reserved override
  stores but cannot enable without a safe alias). **This test uses only this
  plan's own fixtures — it never requires
  [05](05-branch-tag-version-mapping.md)'s attestation/binding envelope or
  any CI record** (05 adds that envelope to the same record when it lands;
  the raw field's content is unaffected).
- Unit: the ordering helper orders a fixture set exactly per D2's precedence
  (numeric releases over effective names; equal-rank pairs compare equal;
  standalone labels unordered-but-storable; `latest` resolution per
  D2-as-amended — a set `latest` pin wins, and with the pin unset the computed
  value is the highest public numeric release, prereleases/standalone
  ineligible — the helper exposing both computed and effective values).
- Unit (**total standalone ordering — G2's criterion**): the helper's
  standalone ordering is **deterministic and total over arbitrary
  standalone-label sets**: lexicographic (bytewise ascending) by effective
  name; unique effective names ⇒ no ties (verified over fixture sets with
  mixed prerelease-style and word labels); the comparison reads **no**
  recency, publish-order, or enable-order input; re-running the ordering over
  the same set is stable. **This is the single ordering implementation —
  [09](09-default-version-marker-redirects-and-root-redirect.md)'s default
  fallback consumes this helper's standalone order and never a second
  implementation; that consumption is asserted in 09's own acceptance (a
  forward pointer, never this plan's).**
- Unit: alias lifecycle **at this plan's own landing (staged: no pins, no
  stream-approval state exist yet)** — add/delete-never-move; deletion makes
  the source version non-public **automatically and unconditionally** (the
  pin check is inert before [09](09-default-version-marker-redirects-and-root-redirect.md)
  lands; the stream check inert before
  [16](16-superseded-version-auto-disable.md)); add never enables; visibility
  inherits the target; numeric-alias-on-public requires the recorded
  confirmation flow; collisions rejected. **The pin-protected deletion and
  the head-deletion-suspends-approval cases are [09](09-default-version-marker-redirects-and-root-redirect.md)'s
  and [16](16-superseded-version-auto-disable.md)'s own landing criteria
  (explicit transition tests there), not this plan's** — per standing rule
  2, they are not a non-blocking note here.
- Unit (serving — positive/negative URLs): an aliased **enabled** version's
  **alias URL serves** its content and its **original constant URL returns
  404** while aliased (no silent fallback); an unaliased constant URL serves
  normally; an unknown alias 404s; the versions API **exposes effective
  names only** (the surface [11](11-reader-version-switcher.md)'s switcher
  later consumes — a forward pointer; 11's own landing asserts its
  switcher).
- Unit: the versions API returns versions in that order for a multi-version
  project, under effective names.
- Property-style unit: for the helper, no pair of storable labels compares
  inconsistently (no `a<b`, `b<a` both).
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] `begin_upload` enforces D2's acceptance rule exactly: admission subject
      only to the optional source-ref allow-rule; label constraints bind at
      enablement (unsafe/reserved names need a safe alias; second-schema
      publishes blocked from enablement; colliding constants stored
      non-public pending resolution).
- [ ] **API admission:** a publish carrying a URL-unsafe source ref (e.g.
      containing `/`) is admitted as opaque verbatim metadata and the version
      is stored **non-public with no servable URL** (every derived path
      404s); path-traversal input in the servable-label field is still
      rejected; no blanket path permissiveness is introduced. A `--version`
      override distinct from the source ref selects the **label only** —
      this plan's raw source field stays the exact submitted ref (never
      mislabeled; attestation/binding fields are
      [05](05-branch-tag-version-mapping.md)'s addition, asserted there).
- [ ] **Opaque upload namespace (full flow):** presign → upload → finalize
      completes for an unsafe-source publish with keys entirely inside the
      opaque internal namespace (collision-resistant per project/version, no
      unsafe-ref content, never public-path interpolated); the version is
      recorded non-public; a later safe alias + enablement serves the
      **same** stored objects with **no S3 moves**.
- [ ] The alias lifecycle behaves per D2 **at this plan's own landing**
      (replace/stop-serving, add/delete-never-move with the unconditional
      non-public side effect — no pins or stream state can exist yet —, no
      enable-on-add, inherited visibility, numeric-alias confirmation,
      collision rejection); the **pin-protection** case is
      [09](09-default-version-marker-redirects-and-root-redirect.md)'s landing criterion and
      the **head-deletion-suspends-approval** case is
      [16](16-superseded-version-auto-disable.md)'s — explicit transition
      tests owned and asserted there.
- [ ] The versions API's version order is D2-defined, stable, derived from
      the single ordering helper, and expressed in effective names.
- [ ] **Total standalone ordering (G2's criterion):** the helper orders every
      standalone-label set deterministically — bytewise ascending by unique
      effective name, no ties, no recency input; the shared fixture over
      which determinism and totality are proven is **this plan's own
      deliverable** (the single ordering implementation — no second one
      exists in this plan). That
      [09](09-default-version-marker-redirects-and-root-redirect.md)'s
      default fallback later consumes exactly this helper is **09's own
      acceptance** — a forward pointer, never an assertion of this plan's
      landing.
- [ ] Effective-name serving is observable both ways: an aliased enabled
      version's **alias URL serves** and its **shadowed constant URL returns
      404** (fail-closed, no fallback); unaliased versions serve at their
      constant URLs unchanged.
- [ ] Serving-reader-facing behavior changes are exactly the effective-name
      serving and API ordering items above, and publish-API admission changes
      are exactly the admission items above (allow-rule + unsafe-ref
      storage); all other serving tests pass unmodified, except the fixture
      rework [01](01-serving-publication-gating-and-version-enablement.md)
      scopes and records — intent-preserving, never assertion-weakening).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

D2's resolution (linked, including the amended `latest` clause and rule 2);
CI run link; the metadata storage-shape decision, the alias-store
representation decision, and the opaque-identity representation decision (all
engineering-settled); ordering helper test output, including the
totality/determinism suite over standalone-label sets; the opaque-namespace
full-flow test output.
