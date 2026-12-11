# Plan 11 — Reader version switcher

## Status

Proposed — not implemented.

**Plan type:** Engineering. **Lineage:** formerly plan 09 (renumbered in the
updated-requirements replan; scope unchanged).

## Traceability

**Requirements (updated):** CORE-FUNC-3 (the theme-layer delivery option —
per-documentation-set customisations ride the same surface),
CORE-FUNC-6.

**Register:** A15 (the theme-layer delivery note this plan's surface
participates in).

**Legacy IDs:** SV-3, RC-3 (part) — historical cross-reference only (the
old assessment basis is a deleted working-tree file; state at git
`133a78f`).

## Background & evidence

- SV-3 (Partial): "Separate version URLs and a versions-discovery API exist"
  — verified: `GET /api/v1/versions`
  ([`server.py:284–302`](../doc_hosting/server.py)) returns per-root version
  groups via `grouped_versions`
  ([`services.py:577–595`](../doc_hosting/registry/services.py)). "The host
  does not provide a reader-facing version switcher or add one to served
  HTML; the checked header template has no version control" — verified:
  [`docs/_templates/header.html`](../docs/_templates/header.html) contains a
  logo link only.

## Decision gates

None.

## Goal & bounded outcome

Readers of any served documentation page can switch to another served version
of the same project (and, where multiple languages exist, the same version in
another language) from a version switcher visible on served pages, listing
exactly the versions the versions API reports — which, once
[01](01-serving-publication-gating-and-version-enablement.md) lands, means
enabled+completed publications only.

## Scope

1. Consume the existing versions API as the single data source (no new
   endpoint; it already returns layout, versions, and languages per root).
2. Delivery mechanism — engineering options, none pre-chosen:
   (a) a theme-level template/JS component the documentation build includes
   (fits the Canonical Sphinx stack's theme layer), or
   (b) serve-time injection by doc-hosting into the served HTML.
   The choice is settled at review for accessibility and maintainability; both
   must meet every acceptance criterion.
3. Accessibility and semantics (per project documentation standards): the
   switcher must be operable by keyboard, announce itself to assistive
   technology, and not depend on color/position alone.
4. Interaction with the banner plan [12](12-non-default-version-banner.md):
   the two share the served-HTML delivery surface; design them to coexist
   (coordination note below), but neither depends on the other.

## Non-goals

- Building a new versions API or changing `grouped_versions` semantics
  (ordering is [04](04-versioning-schema-and-ordering.md)'s).
- The banner — [12](12-non-default-version-banner.md).
- **The PDF reader affordance — [13](13-pdf-publishing-serving-and-reader-affordance.md)'s**
  (this plan's surface lists versions/languages only; the affordance is
  13's scope, and its delivery-mechanism decision is recorded there — the
  shared delivery surface is coordinated).
- Switching between *projects* (cross-root navigation is out of scope).
- Modifying the checked-in `docs/` of *this* repository beyond what the chosen
  delivery option requires to demo the mechanism.

## Proposed approach

Ship the switcher as a small client component that, for the current page's
root (derivable from the served URL's project-root match,
`match_project_for_path`, [`services.py:1954–1971`](../doc_hosting/registry/services.py)),
fetches `/api/v1/versions` and renders the current/version/language options,
linking to the same doc path under the target version's **effective name**
(D2's alias rule: an aliased version's original constant URL stops serving —
the versions API surfaces effective names once
[04](04-versioning-schema-and-ordering.md) lands) — falling back to the
target version's index when the page does not exist there — exact fallback is
a review-documented sub-decision of the chosen option, not pre-chosen here.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 04 — the effective-name API surface and alias-serving behavior its links rely on.
- Ordering note: prerequisite 04 (and its chain) completes first; its tests
  never publish through a new surface — any publication-path fixture is
  **state-aware pre/post-[08](08-minimal-publish-credential-cutover.md)**
  with the recorded run stating which credential model applied. No coupled-landing mechanism of any kind exists (the
  [README](README.md) ordering contract).
- Coordination (soft): [12](12-non-default-version-banner.md) (shared
  delivery surface — avoid double injection points);
  [01](01-serving-publication-gating-and-version-enablement.md) (the list
  becomes enabled-only once 01's versions-API filter lands; this plan must
  re-run its tests after 01);
  [04](04-versioning-schema-and-ordering.md) (the API's effective-name
  surface and the alias-serving behavior the links rely on);
  [13](13-pdf-publishing-serving-and-reader-affordance.md) and
  [34](34-github-actions-publish-validation.md) (the stack-compatibility
  acceptance asserts a stack-built documentation set serves with the theme
  assets and client-side components intact **alongside this plan's landed
  injected component** — coordination, never a hard edge).

## Affected components

Option-dependent: served HTML delivery (a `docs/_templates/`-level component
or a serving-layer injection helper in `doc_hosting/server.py`), and the
versions API as data source (unchanged). Tests in `tests/unit/` for the
injection variant; a rendered-page check for the theme variant.

## Data model change & development-reset expectation

N/A — no schema change; the switcher consumes existing API data.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The switcher must treat API data as untrusted input to the served page:
  version/language labels render as text/attribute-safe values only (labels
  are already URL-safe single segments by validation —
  `_validate_slug`/`validate_manifest` upstream — but the component must not
  assume it).
- Links stay same-origin, site-absolute paths derived from validated labels.
- No secrets involved; no new endpoints exposed.

## Rollback

Revert the commits; the mechanism is additive to served HTML, and rollback
restores plain served bytes. No data implications; no guards are installed by
this plan (standing rule 1 not engaged).

## Testing plan

**Ordering note (state-aware):** the multi-version fixture publications are
created through the publication path under whichever credential model is
live at execution — post-[08](08-minimal-publish-credential-cutover.md) the
cutover pair, pre-08 the legacy pair; the recorded run states which applied.
With [04](04-versioning-schema-and-ordering.md) landed (hard dependency),
the effective-name/alias cases are unconditional at this plan's own landing
— no conditional acceptance and no deferred owner. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering
contract).

- Unit: with publications in multiple versions (and languages), the switcher
  data for a page under the project root lists exactly the API's versions,
  links to the same doc path under each, and marks the current one.
- Unit: a page absent under the target version follows the chosen fallback
  behavior, recorded in the review note.
- Unit: switcher links use **effective names** — for an aliased version the
  link points at the alias URL (the shadowed constant URL 404s once
  [04](04-versioning-schema-and-ordering.md) lands); for an unaliased
  version the constant URL.
- If option (b): unit-test that injection never alters served *bytes* when the
  component is disabled, and that non-HTML objects (PDFs, assets) are never
  injected.
- Accessibility validation per project standards (keyboard operability,
  announced label) recorded as a manual check result; automated checks run
  where tooling exists.

## Acceptance criteria

- [ ] A served page shows a switcher listing the project's served versions
      (per the versions API) and linking to its own doc path under each —
      using **effective names** ([04](04-versioning-schema-and-ordering.md)
      has always landed when this plan executes — hard dependency).
- [ ] Unknown/disabled versions never appear once 01's filter is live.
- [ ] The switcher is keyboard-operable and announced to assistive technology
      (manual accessibility check recorded).
- [ ] Non-HTML responses are untouched (if option (b)).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The option-(a)-vs-(b) review decision; rendered-page evidence for both the
switcher and the banner coexistence with 12; accessibility check results; CI
link.
