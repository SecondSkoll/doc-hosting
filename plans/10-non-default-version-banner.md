# Plan 10 — Non-default version banner with per-project off switch

## Status

Proposed — not implemented. Aligned with
[D3](decisions/D3-latest-stable-definition.md) (DECIDED — not implemented).

## Traceability

SV-6, RC-3 (part).

## Background & evidence

- SV-6 (Missing): "There is neither a default/latest-stable designation nor a
  banner setting. Serving returns stored HTML bytes without inserting a
  banner" — verified: `_fetch_object`
  ([`server.py:154–165`](../doc_hosting/server.py)) returns the stored bytes
  with an inferred media type and nothing else; the catch-all
  (`:310–337`) adds no markup.
- The requirement is a banner on non-default versions **with an off switch**
  — both the designation source and the switch are needed; the designation is
  D3's resolved **`stable` marker** — an **identity**, not an ordering
  computation ([08](08-versioning-schema-and-ordering.md)'s ordering does not
  define it, and an independently pinned `default` can differ from it).

## Decision gates

[D3](decisions/D3-latest-stable-definition.md) — DECIDED — not implemented:
the designation is the maintainer-set **`stable` marker**, **directly
reassigned** by a maintainer (the custom-alias add/delete-never-move lifecycle
and its source-goes-non-public side effect **do not apply** to it), stored
and changed through the dashboard with audit. With `stable` unset,
`/docs/stable/…` returns **404** and — per this plan's no-designation clause —
no banner renders. This plan consumes the marker as its designation.

## Goal & bounded outcome

Served pages of every version that is not the project's `stable` designation
(per D3's resolved marker) display a banner naming the designation and
linking to it — at its **effective-name URL** (D2's alias rule) — with an
audited per-project off switch that suppresses the banner for that project
entirely. The banner's target is the **`stable` designation itself** — *not*
the root redirect's target when an independently pinned `default` differs.

## Scope

1. Banner computation: determine "non-designated" per served page's version
   by **identity comparison with the project's `stable` marker** (stored by
   [06](06-default-version-and-root-redirect.md)) — **not** by
   [08](08-versioning-schema-and-ordering.md)'s ordering and **not** by the
   default-redirect target (an independently pinned `default` can differ from
   `stable`; the banner marks non-`stable` versions, including a pinned
   default's version when it is not the designated `stable`).
2. Per-project off switch: a persisted project setting toggled through a
   service function + thin admin adapter with `AuditEvent` per mutation
   (project conventions).
3. Delivery: rendered into the served HTML for pages of non-default versions
   (engineering option — shared with [09](09-reader-version-switcher.md):
   serve-time injection vs. a theme component; must be decided consistently
   with 09's review note).
4. Semantics: only *pages* (HTML) of non-designated versions get the banner;
   the designation version's pages and non-HTML objects never do.

## Non-goals

- Marker persistence and target resolution —
  [06](06-default-version-and-root-redirect.md)'s (this plan **consumes** the
  stored designation read-only).
- Defining "latest stable" — [D3](decisions/D3-latest-stable-definition.md).
- Version ordering — [08](08-versioning-schema-and-ordering.md)'s (not how
  the banner's designation is computed).
- The version switcher — [09](09-reader-version-switcher.md) (coexists on the
  same delivery surface; neither injects the other).
- Any per-*version* (as opposed to per-project) switch — the requirement names
  a per-project off switch; narrower controls are out of scope.

## Proposed approach

Consume D3's designation (via [06](06-default-version-and-root-redirect.md)'s
marker storage); compute **identity non-equality with `stable`** at delivery
time for HTML responses; the off switch short-circuits the computation per
project. The banner links to the designation version's **effective-name URL**
([08](08-versioning-schema-and-ordering.md)'s alias rule — consumed
read-only, no dependency on its ordering). The banner's markup/styling
follows the project's documentation component conventions
(Vanilla-framework-friendly, accessible markup); content wording is a
review-documented detail, not pre-chosen.

## Dependencies & coordination

- Hard dependencies: [D3](decisions/D3-latest-stable-definition.md), [06](06-default-version-and-root-redirect.md)
  (the marker storage this plan reads — without it no designation exists and
  the banner can never render; this plan's acceptance requires a visible
  banner).
- Coordination (soft): [09](09-reader-version-switcher.md) (single delivery
  mechanism decision); [08](08-versioning-schema-and-ordering.md) (the
  designation's effective-name URL for the banner link);
  [06](06-default-version-and-root-redirect.md) (the banner must **not**
  follow the root redirect's target when it differs from `stable`).

## Affected components

Option-dependent serving path (`doc_hosting/server.py` injection or theme
component), `doc_hosting/registry/models.py` (project setting),
`doc_hosting/registry/services.py` (toggle function),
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
(standing rule 1 not engaged).

## Testing plan

**Rollout execution: before-group or after-group (never inside the
deployment window).**
The banner fixtures (published, enabled versions with a set `stable`
marker) are created through the publication path; the recorded run states
which side of the `{04, 05}` group applied (the [README](README.md)
rollout contract). Owner of post-group revalidation: none.

- Unit: a non-designated version's HTML page carries the banner linking to the
  `stable` designation's **effective-name URL**; the designation version's
  page does not; a non-HTML object never carries it.
- Unit: toggling the project switch off suppresses the banner for every
  version of that project, on the next request; toggling is audited per
  mutation.
- Unit: with no designation resolvable (D3's no-designation clause), no
  banner renders anywhere.
- Unit: the banner always links to a **public** designation — D3's
  user-confirmed target-eligibility rule rejects setting `stable` on a
  non-public version (and never enables implicitly), so a designation's
  target is always public.
- Unit (**disagreement case**): with the independently-set `default` pin
  designating a **different** version than `stable`, the banner marks every
  non-`stable` version — **including the pinned default's version** when it
  is not the designated `stable` — and links to the `stable` version's
  effective-name URL, never to the default-redirect target.
- Accessibility: banner is announced to assistive technology and dismissible
  or at minimum non-obstructive per the chosen markup — manual check recorded.
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] Pages of non-`stable` versions show the banner; the designated
      version's pages do not — by **identity** with the `stable` marker (not
      by ordering, not by the default-redirect target: covered by the
      disagreement-case test above).
- [ ] The per-project off switch suppresses it project-wide, reversibly, and
      each toggle is audited.
- [ ] Non-HTML responses are byte-identical with and without the feature.
- [ ] No banner renders when D3's designation cannot resolve.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

D3's resolution (linked); the shared delivery-mechanism decision with 09;
CI run link; rendered before/after captures; accessibility check results.
