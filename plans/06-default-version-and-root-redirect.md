# Plan 06 — Default version and root redirect

## Status

Proposed — not implemented. Aligned with
[D4](decisions/D4-default-language-selection.md) and
[D3](decisions/D3-latest-stable-definition.md) (both DECIDED — not
implemented).

## Traceability

SV-4, RK-4, RC-3 (part).

## Background & evidence

- SV-4 (Missing): "`Project` has no default-version field"
  ([`models.py:34–72`](../doc_hosting/registry/models.py)). "Under the normal
  language-and-version layout, `/docs` returns 404 rather than selecting a
  version" ([`tests/unit/test_serving.py:56–60`](../tests/unit/test_serving.py)).
  Verified: `parse_serving_url`
  ([`services.py:1974–2007`](../doc_hosting/registry/services.py)) returns
  `None` when the URL remainder has fewer segments than the enabled
  dimensions.
- RK-4: the root-to-default example does not say how to choose a language —
  the D4 resolution answers it.
- `parse_serving_url` already yields a redirect action for the layout root
  without a trailing slash (`:2000–2002`), consumed by the catch-all
  ([`server.py:330–331`](../doc_hosting/server.py)) — the serving layer, not
  the redirect store, is the natural home for this mechanism.

## Decision gates

[D4](decisions/D4-default-language-selection.md) and
[D3](decisions/D3-latest-stable-definition.md) — both DECIDED — not
implemented. D4 fixes the *language* half: deployment-wide default language
**English**; the default URL layout is `/<root>/<version>/` (language segment
absent unless the project configures the language dimension, English then
appearing as `/en/`); fallback — if the resolved version has no `en`
publication but exactly one language is available, redirect to that sole
language, otherwise 404; segment order language-before-version. D3 fixes the
*version* half: the default follows D3's `default` marker, resolving to an
**independently-set pin** if present, else `stable` if set and public, else
`latest` (the highest **public numeric** release per D2; prereleases and
standalone labels are ineligible). If `default` has no resolvable public
target, the project root and `/docs/default/…` return **404** —
**including a standalone-only project** (e.g. only `main` published), where
`latest` never resolves. A *derived* default pins nothing (D3). D3's
**target-eligibility rule (user-confirmed "Require an enabled target")**:
`stable` — and, by consistent application of the same answer, the
independently-set `default` pin — may designate only an **enabled
(public)** version; the designation is **rejected** while the target is
non-public, and selecting `stable` **never enables** implicitly (setting it
cannot bypass any check). A set `stable` therefore always has a public
target, and `/docs/stable/…` 404s only while `stable` is unset.

## Goal & bounded outcome

D3's `default`-marker resolution (independent pin → stable → latest) plus a
root→default redirect issued at the serving/layout-parse layer: a request for
the bare project root (and, where dimensions are enabled, the language-root)
redirects (307, matching the existing layout-root redirect) to the resolved
version's **declared effective-name URL** (D2's alias rule — an alias, when
present, replaces the source constant in the serving URL, resolved via
[08](08-versioning-schema-and-ordering.md)'s mapping). Only `default`
redirects; `stable` and `latest` **serve content at both the marker URL and
the version URL** (D3) — **this plan owns that marker-URL serving
resolution** (marker segment → target version's content) as part of its
target-resolution ownership. The mechanism must never create a row in the
guarded general-redirect store, so it can never trip the root-shadow guard.

## Scope

1. **Marker/pin persistence (this plan's ownership):** storage for D3's
   **independently-set `default` pin** and the **`stable` marker** (e.g.,
   fields on `Project` vs. a marker relation — the representation is a
   D3-deferred engineering detail), plus consumption of
   [08](08-versioning-schema-and-ordering.md)'s ordering helper for the
   D2-derived `latest` computation; no resolvable public target ⇒ 404
   (preserving today's bare-root behavior in that state).
2. **Pure target resolution + marker-URL serving (this plan's ownership):**
   extend `parse_serving_url` (or a helper it calls) to (a) resolve the
   default when the URL stops short of the enabled dimensions, applying D4's
   language rule (default English; if the resolved version has no `en`
   publication but exactly one language is available, redirect to that sole
   language; otherwise 404) and emitting the target at the version's
   **effective-name URL** (D2's alias rule, resolved via 08's mapping); the
   catch-all's existing `{"action": "redirect"}` handling serves it
   unchanged — and (b) resolve a `stable`/`latest` **marker segment** to its
   target version's content (**served, not redirected**; content then flows
   through [01](01-serving-publication-gating-and-version-enablement.md)'s
   membership gate like any version URL).
3. Audited service functions + thin dashboard adapters to set/clear the
   `default` pin and to set/reassign/clear the `stable` marker (D3's
   designation management; the target-eligibility rule is enforced **inside
   these service functions** — setting a marker/pin never bypasses any check
   and never enables; these mutations join
   [05](05-project-modification-authorization.md)'s operation table).
4. **Pin protection on alias deletion (this plan's landing criterion, with
   08's alias machinery):** deleting the custom alias of a version holding a
   set `stable` marker or an independently-set `default` pin **fails with
   the clearly-stated prevention** ("clear or reassign the marker first") —
   the alias and the version's public state are untouched (D3's protection,
   applied to 08's alias-delete path; silent while untriggered).

## Non-goals

- Redesigning the root-shadow guard or adding staff redirects above one
  version — [07](07-redirects-above-one-version.md) (which must preserve this
  dedicated mechanism — coordination noted there).
- Banner/switcher behavior — [09](09-reader-version-switcher.md), [10](10-non-default-version-banner.md).
- Any change to the general redirect store, its guards
  (`_validate_redirect_paths:793–812`, `_ensure_no_root_shadow:815–834`), or
  its cache.
- The schema, ordering helper, effective-name mapping, and alias lifecycle —
  [08](08-versioning-schema-and-ordering.md)'s (this plan consumes them; it
  adds **no** alias control of its own).
- Stream-approval state — [15](15-superseded-version-auto-disable.md)'s.

## Proposed approach

Because ordinary redirect creation rejects a source that shadows a registered
root (verified: `_ensure_no_root_shadow`, `services.py:815–834`), the
default-version redirect is implemented as a **dedicated mechanism in the
serving path**, not a `Redirect` row: `parse_serving_url` consults the
project's **`default` pin, `stable` marker, and (via
[08](08-versioning-schema-and-ordering.md)'s helper) the `latest`
computation** (+ D4's language rule) only when the URL under-fills the
enabled dimensions, and emits the same redirect action shape it already emits
for the trailing-slash case. Marker **serving** (`stable`/`latest` segments)
resolves the marker to its target version and then flows through the ordinary
membership-gated object path. The resolution logic is a **pure function over
the marker/pin stores** — effective names come from 08; this plan adds no
alias control of its own (no circular dependency).

## Dependencies & coordination

- Hard dependencies: [D4](decisions/D4-default-language-selection.md),
  [D3](decisions/D3-latest-stable-definition.md) (the designation model),
  [08](08-versioning-schema-and-ordering.md) (the ordering helper for the
  `latest` computation, the effective-name mapping the redirect targets —
  a pure-function consumption; **no circular control**: 08 never consults
  markers — and the alias-delete path this plan's pin protection hooks).
  [01](01-serving-publication-gating-and-version-enablement.md) therefore
  always lands before this plan (via 08's edge), and its membership gate is
  the single serving state at this plan's execution.
- Coordination (soft): [07](07-redirects-above-one-version.md) (guard
  redesign must not absorb or block this mechanism);
  [01](01-serving-publication-gating-and-version-enablement.md) (target
  eligibility per the contract);
  [10](10-non-default-version-banner.md) (banner keyed to the `stable`
  marker this plan stores — note the banner follows the **stable
  designation**, which can differ from this plan's default-redirect
  target).

## Affected components

`doc_hosting/registry/models.py` (**`default`-pin and `stable`-marker
storage** — representation deferred per D3), `doc_hosting/registry/services.py`
(`parse_serving_url` target resolution **and marker-URL serving
resolution**, set/reassign/clear functions for the pin and the marker, the
pin-protection check on the alias-delete path), `doc_hosting/registry/admin.py`/dashboard (adapters),
`doc_hosting/server.py` (no code change — redirect action handling exists at
`:330–331`; serving **behavior** changes via services: marker URLs serve),
`tests/unit/` (serving, layout changes).

## Data model change & development-reset expectation

Schema change: the **`default`-pin and `stable`-marker storage**
(representation is D3's deferred engineering detail — e.g., fields on
`Project` vs. a marker relation). Fresh state; no backfill proposed or
permitted (unset markers = today's 404 behavior, so nothing needs
converting).

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Fail closed: unset/unpublishable/disabled default ⇒ 404 (existing behavior),
  never a redirect loop or a guess (never derive a default from object
  existence under the prefix — contract clause). Marker-URL serving is
  fail-closed the same way: an unset marker 404s; a marker whose target
  becomes non-public is **blocked from existing** (target eligibility at
  designation + pin protection) — no disabled content is ever exposed.
- The redirect target is always a site-absolute path built from the project's
  normalized root and labels (no reflection of request input beyond the
  matched root).
- Setting/clearing/reassigning the pin and the marker is audited; the
  target-eligibility rule is enforced inside the service functions (no check
  is bypassed); no secrets involved.
- Redirect loops remain impossible: the target always adds segments, never
  removes them.

## Rollback

Revert the commits; the marker/pin stores are additive and the serving-layer
branch is guarded by "any marker/pin set," so rollback restores 404 behavior
without data changes. Reset development state per the expectation above if
needed. **Guard-retention note (standing rule 1):** the target-eligibility
and pin-protection checks are guards — a rollback that removed them while
leaving designations in place could expose a disabled version through a
marker URL; so once [10](10-non-default-version-banner.md)/
[15](15-superseded-version-auto-disable.md) consume these stores, rollback
follows rule 1 (retain the guard commits, or stop the designation/serving
routes first and prove with the negative tests that a disabled target still
404s and a pin-protected version is still protected). The reset is never
the protection.

## Testing plan

**Rollout execution: before-group or after-group (never inside the
deployment window).** The marker/pin fixtures are published, enabled
versions created through the publication path; the recorded run states
which side of the `{04, 05}` group applied (the [README](README.md)
rollout contract). At this plan's execution,
[01](01-serving-publication-gating-and-version-enablement.md)'s membership
gate has **always** landed (via 08's semantic edge — the earlier soft-edge
conditional is resolved): marker serving flows through the
gate, and a disabled target 404s. Owner of post-group revalidation: none.

- Unit: bare project root with a set default redirects to the default's
  canonical **effective-name** URL (307) per the project's layout, including
  both language+version and version-only layouts with D4's language rule
  applied (default English; sole-language fallback; otherwise 404).
- Unit: resolution order — independently-set pin wins; pin absent + `stable`
  set and public ⇒ the stable version; neither ⇒ `latest` (highest public
  numeric release only).
- Unit: no resolvable public target ⇒ 404 — **including a standalone-only
  project** (e.g. only `main` published), and `/docs/default/…` likewise 404s
  (regression guard for `test_serving.py:56–60`'s behavior class).
- Unit: `stable` designation on a currently **non-public** version is
  **rejected** (D3's user-confirmed target-eligibility rule); selecting
  `stable` **never enables** implicitly; the same enabled-target rule applies
  to the independently-set `default` pin; `/docs/stable/…` 404s only while
  `stable` is unset (a set `stable` always has a public target).
- Unit: **marker URLs serve, they do not redirect** — `/docs/stable/<page>`
  and `/docs/latest/<page>` return the target version's content (200), while
  `/docs/default/<page>` **redirects** to the target's effective-name URL.
  Marker serving flows through
  [01](01-serving-publication-gating-and-version-enablement.md)'s membership
  gate (always landed at this plan's execution, via 08's semantic edge): a
  disabled target
  404s, and this plan's own rules keep disabled content out of marker
  targets (target eligibility at designation + pin protection).
- Unit (**pin-protected alias deletion — this plan's transition test**):
  with [08](08-versioning-schema-and-ordering.md)'s alias machinery landed,
  deleting the custom alias of a version holding a set `stable` marker (or
  an independently-set `default` pin) **fails with the clearly-stated
  prevention** ("clear or reassign the marker first"); the alias, the
  designation, and the version's public state are all unchanged; an
  equivalent attempt via the alias "move" dance (delete + re-add elsewhere)
  fails at the delete step the same way.
- Unit: set/reassign/clear of the pin and the marker are audited service
  functions; a designation attempt on a non-public version fails with **no
  state change** (and no audit event beyond the recorded rejection).

## Acceptance criteria

- [ ] `GET` of a project's bare root with a resolvable default redirects to
      the resolved version's canonical **effective-name** URL (D2's alias
      rule).
- [ ] Resolution follows pin → stable (set and public) → latest (highest
      public numeric); a *derived* default pins nothing.
- [ ] With no resolvable public target, the current 404 behavior is preserved
      — for the bare root and `/docs/default/…`, including standalone-only
      projects.
- [ ] Marker URLs **serve content** (200) while `default` URLs **redirect**;
      both marker forms resolve through the same target resolution; the
      serving flows through
      [01](01-serving-publication-gating-and-version-enablement.md)'s
      membership gate (always landed at this plan's execution via 08's
      semantic edge).
- [ ] A designation attempt on a non-public version (`stable` or the
      independent pin) is **rejected with no state change**; selecting
      `stable` never enables implicitly; no check is bypassed by the setting
      path.
- [ ] **A pin-protected version's alias cannot be deleted**: the attempt
      fails with the clearly-stated prevention, and the alias, designation,
      and public state are unchanged (explicit transition test above).
- [ ] The marker/pin set-reassign-clear mutations are audited and enforced
      through [05](05-project-modification-authorization.md)'s operation
      table.

## Validation evidence to attach on execution

D4's and D3's resolutions (linked — including D3's user-confirmed
target-eligibility addition); CI run link; the marker-storage
representation decision (D3's deferred detail); captured redirect/404
sequences.
