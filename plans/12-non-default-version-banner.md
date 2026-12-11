# Plan 12 — Non-default version banner with off switch

## Status

Proposed — not implemented. Aligned with
[D3](decisions/D3-latest-stable-definition.md) (DECIDED — not implemented,
amended per the updated-requirements precedence — revision pending owner
approval).

**Plan type:** Engineering. **Lineage:** formerly plan 10 (renumbered and
amended in the updated-requirements replan; the banner reference is recorded
as a design gate).

## Traceability

**Requirements (updated):** HV-FUNC-3, HV-FUNC-3a; supports HV-CONF-1
(consumes the designation the requirement selects).

**Register:** A18 (the banner reference recorded as design gate G5).
**Legacy IDs:** SV-6, RC-3 (part) — historical cross-reference only (the
old assessment basis is a deleted working-tree file; state at git
`133a78f`).

## Background & evidence

- SV-6 (Missing): "There is neither a default/latest-stable designation nor
  a banner setting. Serving returns stored HTML bytes without inserting a
  banner" — verified: `_fetch_object`
  ([`server.py:154–165`](../doc_hosting/server.py)) returns the stored bytes
  with an inferred media type and nothing else; the catch-all
  (`:310–337`) adds no markup.
- The requirement is a banner on non-default versions **with an off switch**
  — both the designation source and the switch are needed; the designation is
  D3's resolved **`stable` marker** — an **identity**, not an ordering
  computation ([04](04-versioning-schema-and-ordering.md)'s ordering does not
  define it, and an independently pinned `default` can differ from it).
- HV-FUNC-3 (verbatim, `updated-requirements.md:90`): the banner notifies a
  user that "the version they are using is not the latest / stable version"
  — the slash's reading is a banner-reference ruling: **design gate G5
  (proposed): keyed to the `stable` designation by identity** (a version
  newer than the designated stable still carries the banner); the
  disagreement-case test reads the gate's recorded value.

## Decision gates

[D3](decisions/D3-latest-stable-definition.md) — DECIDED — not implemented,
**amended per the updated-requirements precedence** (revision pending owner
approval): the designation is the maintainer-set **`stable` marker**,
**directly reassigned** by a maintainer (the custom-alias
add/delete-never-move lifecycle and its source-goes-non-public side effect
**do not apply** to it), stored and changed through the dashboard with
audit. With `stable` unset, `/docs/stable/…` redirects are absent (the
marker URL has no target) and — per this plan's no-designation clause —
no banner renders. This plan consumes the marker as its designation. The
banner reference itself is **design gate G5 (proposed: keyed to the
`stable` designation by identity)** — the owner approves or adjusts the
recorded value before this plan executes, and changing it changes only the
disagreement-case test's expected value, never the plan's structure.

## Goal & bounded outcome

Served pages of every version that is not the project's `stable` designation
(per D3-as-amended and gate G5's recorded value) display a banner naming the
designation and linking to it — at its **effective-name URL** (D2's alias
rule) — with an audited per-project off switch that suppresses the banner
for that project entirely. The banner's target is the **`stable`
designation itself** — *not* the root redirect's target when an
independently pinned `default` differs.

## Scope

1. Banner computation: determine "non-designated" per served page's version
   by **identity comparison with the project's `stable` marker** (stored by
   [09](09-default-version-marker-redirects-and-root-redirect.md)) — per design
   gate G5's recorded value — **not** by
   [04](04-versioning-schema-and-ordering.md)'s ordering and **not** by the
   default-redirect target (an independently pinned `default` can differ from
   `stable`; the banner marks non-`stable` versions, including a pinned
   default's version when it is not the designated `stable`).
2. Per-project off switch: a persisted project setting toggled through a
   service function + thin admin adapter with `AuditEvent` per mutation
   (project conventions). **The off-switch mutation tier is maintainers of
   the project + staff via [07](07-operation-authorization-enforcement.md)'s
   operation table (M8; enforced inside the service function at this
   plan's own landing, fail-closed when identity cannot be resolved).**
3. Delivery: rendered into the served HTML for pages of non-designated
   versions (engineering option — shared with
   [11](11-reader-version-switcher.md): serve-time injection vs. a theme
   component; must be decided consistently with 11's review note).
4. Semantics: only *pages* (HTML) of non-designated versions get the banner;
   the designation version's pages and non-HTML objects never do.

## Non-goals

- Marker persistence and target resolution —
  [09](09-default-version-marker-redirects-and-root-redirect.md)'s (this plan
  **consumes** the stored designation read-only).
- Defining "latest stable" — [D3](decisions/D3-latest-stable-definition.md)
  (the banner-reference reading is gate G5's recorded value).
- Version ordering — [04](04-versioning-schema-and-ordering.md)'s (not how
  the banner's designation is computed).
- The version switcher — [11](11-reader-version-switcher.md) (coexists on the
  same delivery surface; neither injects the other).
- Any per-*version* (as opposed to per-project) switch — the requirement names
  a per-project off switch; narrower controls are out of scope.

## Proposed approach

Consume D3-as-amended's designation (via [09](09-default-version-marker-redirects-and-root-redirect.md)'s
marker storage); compute **identity non-equality with `stable`** (gate G5's
recorded value) at delivery time for HTML responses; the off switch
short-circuits the computation per project. The banner links to the
designation version's **effective-name URL**
([04](04-versioning-schema-and-ordering.md)'s alias rule — consumed
read-only, no dependency on its ordering). The banner's markup/styling
follows the project's documentation component conventions
(Vanilla-framework-friendly, accessible markup); content wording is a
review-documented detail, not pre-chosen.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** D3, 09, 03 — the designation; the stored `stable` marker it reads; and 03's membership model, which the banner off-switch tier's maintainers-of-the-project check enforces against.
- Ordering note: prerequisites D3/09 complete first; the banner fixtures
  (published, enabled versions with a set `stable` marker) are created
  through the publication path under whichever credential model is live at
  execution — post-[08](08-minimal-publish-credential-cutover.md) the
  cutover pair, pre-08 the legacy pair; the recorded run states which
  applied. No coupled-landing mechanism of any kind exists (the
  [README](README.md) ordering contract).
- Coordination (soft): [11](11-reader-version-switcher.md) (single delivery
  mechanism decision); [04](04-versioning-schema-and-ordering.md) (the
  designation's effective-name URL for the banner link); 09 (the banner
  must **not** follow the root redirect's target when it differs from
  `stable`); [34](34-github-actions-publish-validation.md) (its
  stack-compatibility acceptance asserts the banner's injected component
  alongside the stack's theme assets — coordination).

## Affected components

Option-dependent serving path (`doc_hosting/server.py` injection or theme
component), `doc_hosting/registry/models.py` (project setting),
`doc_hosting/registry/services.py` (toggle function + its tier check),
`doc_hosting/registry/admin.py` (adapter), `tests/unit/`.

## Data model change & development-reset expectation

Schema change: the per-project banner setting. Fresh state; default (banner
on) applies to new rows; no backfill proposed or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Injection must operate only on HTML responses and must escape every dynamic
  value (version labels, designation, link) — banner content is derived from
  validated control-plane data but must not assume it.
- Non-HTML objects (PDFs, assets) are never modified.
- The off switch is audited; no secrets involved.

## Rollback

Revert the commits; reset development state per the expectation above. Served
bytes return to stored-HTML verbatim. No guards are installed by this plan
(standing rule 1 not engaged — the off-switch tier check travels with its own
service function and is covered by that mutation's negative tests, per
[07](07-operation-authorization-enforcement.md)'s standing rule).

## Testing plan

**Ordering note (state-aware):** the banner fixtures (published, enabled
versions with a set `stable` marker) are created through the publication
path under whichever credential model is live at execution — post-08 the
cutover pair, pre-08 the legacy pair; the recorded run states which applied.
No coupled-landing mechanism of any kind exists (the
[README](README.md) ordering contract).

- Unit: a non-designated version's HTML page carries the banner linking to
  the `stable` designation's **effective-name URL**; the designation
  version's page does not; a non-HTML object never carries it.
- Unit: toggling the project switch off suppresses the banner for every
  version of that project, on the next request; toggling is audited per
  mutation; a non-maintainer identity is rejected fail-closed on the toggle
  (the M8 tier).
- Unit: with no designation resolvable (D3's no-designation clause), no
  banner renders anywhere.
- Unit: the banner always links to a **public** designation — D3's
  user-confirmed target-eligibility rule rejects setting `stable` on a
  non-public version (and never enables implicitly), so a designation's
  target is always public.
- Unit (**disagreement case — reads design gate G5's recorded value**): with
  the independently-set `default` pin designating a **different** version
  than `stable`, the banner marks every non-`stable` version — **including
  the pinned default's version** when it is not the designated `stable` —
  and links to the `stable` version's effective-name URL, never to the
  default-redirect target. *(If the owner adjusts gate G5's value, this
  test's expected value changes with the recorded gate — nothing else in
  this plan does.)*
- Accessibility: banner is announced to assistive technology and dismissible
  or at minimum non-obstructive per the chosen markup — manual check
  recorded.
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] Pages of non-`stable` versions show the banner; the designated
      version's pages do not — by **identity** with the `stable` marker per
      gate G5's recorded value (not by ordering, not by the
      default-redirect target: covered by the disagreement-case test
      above).
- [ ] The per-project off switch suppresses it project-wide, reversibly,
      and each toggle is audited (maintainers + staff tier, fail-closed for
      other identities).
- [ ] Non-HTML responses are byte-identical with and without the feature.
- [ ] No banner renders when D3's designation cannot resolve.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

D3's amended resolution (linked); the shared delivery-mechanism decision with
11; gate G5's recorded value (owner-approved or adjusted before execution);
CI run link; rendered before/after captures; accessibility check results.
