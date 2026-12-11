# Plan 09 — Default version, marker redirects and root redirect

## Status

Proposed — not implemented. Aligned with
[D4](decisions/D4-default-language-selection.md) and
[D3](decisions/D3-latest-stable-definition.md) (both DECIDED — not
implemented; D3 amended per the updated-requirements precedence — revision
pending owner approval).

**Plan type:** Engineering. **Lineage:** formerly plan 06 (renumbered and
amended in the updated-requirements replan; the marker semantics are
requirement-conforming amendments, not a re-decision).

## Traceability

**Requirements (updated):** CORE-FUNC-5/5a, CORE-CONF-11, HV-CONF-1/1a,
HV-CONF-3a1; supports CORE-CONF-6 (the alias interplay its pin protection
guards), CORE-PERF-3 (the timed designation step), CORE-REL-4 (the
designation re-pointing capability), CORE-ACC-2 (the designation
adapters), HV-FUNC-3 (the marker storage the banner reads).

**Register:** A2 (marker redirect), A3 (the `latest` pin's consumption),
A16 (the total automatic default).
**Legacy IDs:** SV-4, RK-4, RC-3 (part) — historical cross-reference only
(the old assessment basis is a deleted working-tree file; state at git
`133a78f`).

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
- HV-CONF-1a (verbatim, `updated-requirements.md:96`): "The system redirects
  latest / stable versions to the version selected" — the decided
  serve-at-marker-URL behavior (D3's prior serving-semantics clause) is
  superseded by the amended record (see Decision gates).
- CORE-FUNC-5 (verbatim, `updated-requirements.md:24`): "The system sets an
  automatic "default" version if none is configured by a maintainer" —
  unconditional: the automatic default must be total over every nonempty
  public set (the amended D3 chain below).

## Decision gates

[D4](decisions/D4-default-language-selection.md) and
[D3](decisions/D3-latest-stable-definition.md) — both DECIDED — not
implemented; **D3 is amended per the updated-requirements precedence**
(revision pending owner approval). D4 fixes the *language* half:
deployment-wide default language **English**; the default URL layout is
`/<root>/<version>/` (language segment absent unless the project configures
the language dimension, English then appearing as `/en/`); fallback
amended per D4-as-amended (adversarial finding 5) — if the resolved
version has no `en` publication, redirect to the sole language if exactly
one is available, else the **bytewise-smallest available language label**
(D4's deterministic language fallback — a proposed design gate whose
totality is mandated); **the bare root never 404s while the project has
public versions in any language**; segment order language-before-version.
D3-as-amended fixes the *version* half:

- **`default`-marker resolution chain (total and deterministic):** pin →
  `stable` (set and public) → `latest` (pin, else the computed G1 fallback)
  → computed numeric `latest` (highest public numeric release, when any
  public numeric release exists) → **standalone fallback (design gate G2,
  resolved-conforming): the lexicographically (bytewise) smallest effective
  name among the project's public versions** → 404 **only when the project
  has zero public versions**. The chain is total over every nonempty public
  set: pins are unique; the numeric order is total in a valid state (D2
  rule 7 keeps equal-rank pairs from joint enablement); effective names are
  unique per project (D2's collision rules), so the bytewise fallback has
  no ties and covers the multiple-public-standalone case (`main`,
  `develop`, …) exactly as it covers a sole standalone version. **No
  recency/newest assumption is used anywhere.** A 404-with-public-versions
  outcome would require an explicit owner-approved requirements exception;
  none is approved. The standalone fallback consumes exactly
  [04](04-versioning-schema-and-ordering.md)'s total standalone ordering
  helper (never a second implementation).
- **Marker-URL semantics (M3):** `stable` and `latest` marker URLs
  **redirect (30x; status class per design gate G4 — proposed 307,
  matching the existing default-redirect shape) to the selected version's
  effective-name URL**; `default` continues to redirect. (The prior
  serve-at-marker-URL behavior is retained only as annotated history; this
  plan's tests assert the redirect; the target then flows through
  [01](01-serving-publication-gating-and-version-enablement.md)'s membership
  gate like any version URL.) D3's pins/protection/target-eligibility are
  unchanged.

## Goal & bounded outcome

D3-as-amended's `default`-marker resolution (independent pin → stable →
latest → computed numeric latest → standalone fallback) plus a
root→default redirect issued at the serving/layout-parse layer: a request
for the bare project root (and, where dimensions are enabled, the
language-root) redirects (307, matching the existing layout-root redirect)
to the resolved version's **declared effective-name URL** (D2's alias rule —
an alias, when present, replaces the source constant in the serving URL,
resolved via [04](04-versioning-schema-and-ordering.md)'s mapping).
`stable`, `latest`, and `default` marker URLs **all redirect** (30x per gate
G4 — proposed 307) to their resolved target's effective-name URL. The
mechanism must never create a row in the guarded general-redirect store, so
it can never trip the root-shadow guard.

## Scope

1. **Marker/pin persistence (this plan's ownership):** storage for D3's
   **independently-set `default` pin**, the **`stable` marker**, **and the
   `latest` pin (M2 — a maintainer-selected single version, the same
   storage/reassignment pattern as `stable`)** (e.g., fields on `Project`
   vs. a marker relation — the representation is a D3-deferred engineering
   detail), plus consumption of [04](04-versioning-schema-and-ordering.md)'s
   ordering helper for the D2-derived `latest` computation (the helper
   exposes the computed and effective values; this plan never re-implements
   either).
2. **Pure target resolution + marker-URL redirect (this plan's ownership):**
   extend `parse_serving_url` (or a helper it calls) to (a) resolve the
   default when the URL stops short of the enabled dimensions, applying
   D4-as-amended's language rule (default English; sole language if
   exactly one is available, else the bytewise-smallest available
   language label — the root never 404s while the project has public
   versions in any language; 404 only at zero public versions) and
   emitting the target at the version's
   **effective-name URL** (D2's alias rule, resolved via 04's mapping); the
   catch-all's existing `{"action": "redirect"}` handling serves it
   unchanged — and (b) resolve a `stable`/`latest` **marker segment** to its
   target version and issue a **30x redirect (class per design gate G4 —
   proposed 307) to the target's effective-name URL** (never serve content
   at the marker URL); the target then flows through
   [01](01-serving-publication-gating-and-version-enablement.md)'s membership
   gate like any version URL.
3. Audited service functions + thin adapters on
   [03](03-project-ownership-and-maintainer-model.md)'s authenticated
   maintainer surface to set/clear the
   `default` pin and to set/reassign/clear the `stable` and `latest` markers
   (D3's designation management for all three designations; the
   target-eligibility rule is enforced **inside these service functions** —
   setting a marker/pin never bypasses any check and never enables; the
   mutation tiers are maintainers of the project + staff via
   [07](07-operation-authorization-enforcement.md)'s operation table, M8).
4. **Pin protection on alias deletion and manual disable (this plan's
   landing criterion — adversarial finding 6):** deleting the custom alias
   of a version holding a set `stable` marker, a set `latest` marker, or an
   independently-set `default` pin **fails with the clearly-stated
   prevention** ("clear or reassign the marker first") — the alias, the
   designation, and the version's public state are untouched (D3's
   protection, applied to 04's alias-delete path; silent while
   untriggered); **and the same protection is wired into
   [01](01-serving-publication-gating-and-version-enablement.md)'s
   enable/disable toggle** — an attempt to manually disable a pinned
   version through 01's toggle fails with the same prevention and no state
   change (D3's "a set marker always has a public target" guarantee,
   asserted here at this plan's own landing, never left to 01's
   conditional acceptance).

## Non-goals

- Redesigning the root-shadow guard or adding redirects above one version —
  [10](10-redirects-above-one-version-maintainer-surface.md) (which must preserve
  this dedicated mechanism — coordination noted there).
- Banner/switcher behavior — [11](11-reader-version-switcher.md), [12](12-non-default-version-banner.md).
- Any change to the general redirect store, its guards
  (`_validate_redirect_paths:793–812`, `_ensure_no_root_shadow:815–834`), or
  its cache.
- The schema, ordering helper, effective-name mapping, and alias lifecycle —
  [04](04-versioning-schema-and-ordering.md)'s (this plan consumes them; it
  adds **no** alias control of its own).
- Stream-approval state — [16](16-superseded-version-auto-disable.md)'s.

## Proposed approach

Because ordinary redirect creation rejects a source that shadows a registered
root (verified: `_ensure_no_root_shadow`, `services.py:815–834`), the
default-version redirect is implemented as a **dedicated mechanism in the
serving path**, not a `Redirect` row: `parse_serving_url` consults the
project's **`default` pin, `stable` marker, `latest` pin, and (via
[04](04-versioning-schema-and-ordering.md)'s helper) the computed `latest`
and total standalone ordering** (+ D4's language rule) only when the URL
under-fills the enabled dimensions, and emits the same redirect action shape
it already emits for the trailing-slash case. Marker **redirects**
(`stable`/`latest` segments) resolve the marker to its target version and
issue the 30x redirect to the target's effective-name URL. The resolution
logic is a **pure function over the marker/pin stores** — effective names
come from 04; this plan adds no alias control of its own (no circular
dependency).

## Dependencies & coordination

- **Prerequisites (hard dependencies):** D3, D4, 04, 03 — the designation model; the language rule; the ordering helper, total standalone ordering, and effective-name mapping its chain consumes; and 03's membership model and authenticated maintainer surface, which the designation adapters' maintainers-of-the-project tier enforces through.
- Ordering note: prerequisites D3/D4/04 complete first; its marker/pin
  fixtures are published, enabled versions created through the publication
  path under whichever credential model is live at execution (post-08 the
  cutover pair; pre-08 the legacy pair — state-aware, recorded). No coupled-landing mechanism of any kind exists (the
  [README](README.md) ordering contract).
- Coordination (soft): [10](10-redirects-above-one-version-maintainer-surface.md)
  (guard redesign must not absorb or block this mechanism);
  [01](01-serving-publication-gating-and-version-enablement.md) (target
  eligibility per the contract);
  [12](12-non-default-version-banner.md) (banner keyed to the `stable`
  marker this plan stores — note the banner follows the **stable
  designation**, which can differ from this plan's default-redirect
  target; design gate G5);
  [37](37-configuration-span-exercise.md) times the configuration journey
  this plan's designations are part of (hard edge recorded there).

## Affected components

`doc_hosting/registry/models.py` (**`default`-pin, `stable`-marker, and
`latest`-pin storage** — representation deferred per D3),
`doc_hosting/registry/services.py` (`parse_serving_url` target resolution
**and marker-URL redirect resolution**, set/reassign/clear functions for
the pin and both markers, the pin-protection check on the alias-delete
path), `doc_hosting/registry/admin.py`/dashboard (adapters),
`doc_hosting/server.py` (no code change — redirect action handling exists
at `:330–331`; serving **behavior** changes via services: marker URLs
redirect), `tests/unit/` (serving, layout changes).

## Data model change & development-reset expectation

Schema change: the **`default`-pin, `stable`-marker, and `latest`-pin
storage** (representation is D3's deferred engineering detail — e.g.,
fields on `Project` vs. a marker relation). Fresh state; no backfill
proposed or permitted (**the derived chain resolves over existing public
versions — no marker rows need converting**: unset pins still resolve
via the fallback chain; no state exists that requires conversion).

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Fail closed: **a default with no resolvable target — only when the
  project has zero public versions — ⇒ 404** (existing behavior class
  preserved); **unset pins are not a 404**: the derived chain still
  resolves via the fallbacks over public versions. Never a redirect loop
  or a guess (never derive a default from object existence under the
  prefix — contract clause). **Kept distinct:** the marker-URL policy,
  per marker — `/docs/stable/…` 404s while the `stable` marker is unset
  (D3(c)'s unset-404 rule, unchanged); `/docs/latest/…` redirects to the
  **effective `latest`** (the pin, else the G1 computed fallback — the
  highest public numeric release) and 404s **only while no effective
  `latest` exists** (pin unset and no public numeric release) — separate
  from the default chain and matching G1, this plan's Goal, and the
  Acceptance's single target resolution. Marker-URL redirection is
  fail-closed the same way: an unset `stable` marker 404s at its marker
  URL; a marker whose target becomes non-public is **blocked from
  existing** (target eligibility at designation + pin protection) — no
  disabled content is ever exposed through a marker redirect.
- The redirect target is always a site-absolute path built from the
  project's normalized root and labels (no reflection of request input
  beyond the matched root).
- Setting/clearing/reassigning the pins and the markers is audited; the
  target-eligibility rule is enforced inside the service functions (no check
  is bypassed); no secrets involved.
- Redirect loops remain impossible: the target always adds segments, never
  removes them.

## Rollback

Revert the commits; the marker/pin stores are additive, and the
serving-layer resolution branch is **not** guarded by "any marker/pin
set" — it resolves the **derived chain including the standalone
fallback**, so a bare-root request with no pins set resolves over public
versions. **Rollback therefore restores the previous bare-root 404
behavior in all states** (the whole resolution feature is reverted —
honestly stated, never "the pins were the gate"); no data changes are
needed. Reset development state per the expectation above if needed. **Guard-retention note (standing rule 1):** the target-eligibility
and pin-protection checks are guards — a rollback that removed them while
leaving designations in place could expose a disabled version through a
marker redirect; so once [12](12-non-default-version-banner.md)/
[16](16-superseded-version-auto-disable.md) consume these stores, rollback
follows rule 1 (retain the guard commits, or stop the designation/serving
routes first and prove with the negative tests that a disabled target still
404s and a pin-protected version is still protected). The reset is never
the protection.

## Testing plan

**Ordering note (state-aware):** the marker/pin fixtures are published,
enabled versions created through the publication path under whichever
credential model is live at execution — post-[08](08-minimal-publish-credential-cutover.md)
the cutover pair, pre-08 the legacy pair; the recorded run states which
applied. At this plan's execution, [01](01-serving-publication-gating-and-version-enablement.md)'s
membership gate has **always** landed (via 04's semantic edge): marker
redirect targets flow through the gate, and a disabled target 404s. No coupled-landing mechanism of any kind exists (the
[README](README.md) ordering contract).

- Unit: bare project root with a set default redirects to the default's
  canonical **effective-name** URL (307) per the project's layout, including
  both language+version and version-only layouts with D4-as-amended's
  language rule applied (default English; sole-language fallback;
  **bytewise-smallest language fallback** when neither applies).
- Unit (**language-dimension totality — the G2 contract across languages**):
  a project whose resolved version publishes in two non-`en` languages
  (no `en` publication) redirects the bare root to the **bytewise-smallest
  language label** (deterministic; re-run stable); a single-language
  project redirects to its sole language; a project with public versions
  in **any** language never 404s at the bare root; 404 is asserted only
  for a project with zero public versions across all languages.
- Unit: resolution order — independently-set pin wins; pin absent + `stable`
  set and public ⇒ the stable version; neither ⇒ `latest` — the `latest`
  **pin** when set (M2), else the computed highest public numeric release
  (G1's proposed fallback).
- Unit (**standalone fallback — G2, resolved-conforming; CORE-FUNC-5's
  unconditional automatic default**): a **standalone-only** project (e.g.
  only `main` published, no pin/`stable`/numeric release) resolves a
  default — the bare root redirects (307) to the standalone version's
  effective-name URL instead of 404ing.
- Unit (**multiple-public-standalone case — the G2 totality test**): a
  project with public standalone versions `main` and `develop` (and no
  pin/`stable`/numeric candidate) redirects the bare root to the
  **lexicographically (bytewise) smallest** effective name
  (`develop` < `main`) — deterministic (re-run stable; the same target
  every time), no recency/publish-order input, consumed from
  [04](04-versioning-schema-and-ordering.md)'s helper (shared fixture with
  04's totality tests — never a second implementation).
- Unit: a **public numeric release takes precedence** over any standalone
  label in the chain; pin/`stable`/`latest`-pin each override the
  fallbacks.
- Unit: **404 is asserted only for a project with zero public versions**
  (bare root and `/docs/default/…` both) — never for a nonempty public set
  (regression guard for `test_serving.py:56–60`'s behavior class, which now
  applies only to the empty-public-set state).
- Unit: `stable` designation on a currently **non-public** version is
  **rejected** (D3's target-eligibility rule); the same enabled-target rule
  applies to the `latest` pin and the independently-set `default` pin;
  selecting a marker **never enables** implicitly; `/docs/stable/…` 404s
  only while the `stable` marker is unset (a set marker always has a
  public target), while `/docs/latest/…` redirects to the **effective
  `latest`** (the pin, else the G1 computed fallback — the highest public
  numeric release) and 404s only while no effective `latest` exists (pin
  unset and no public numeric release).
- Unit (**marker URLs redirect — M3, gate G4's proposed class):**
  `/docs/stable/<page>` and `/docs/latest/<page>` issue a **30x redirect
  (proposed 307)** to the target version's **effective-name URL** — never a
  200-at-marker — while `/docs/default/<page>` redirects as before (root
  and `default` behavior unchanged). The redirect target flows through
  [01](01-serving-publication-gating-and-version-enablement.md)'s membership
  gate: a disabled target 404s, and this plan's own rules keep disabled
  content out of marker targets (target eligibility at designation + pin
  protection).
- Unit (**pin-protected alias deletion — this plan's transition test**):
  with [04](04-versioning-schema-and-ordering.md)'s alias machinery landed,
  deleting the custom alias of a version holding a set `stable` marker, a
  set `latest` marker, or an independently-set `default` pin **fails with
  the clearly-stated prevention** ("clear or reassign the marker first");
  the alias, the designation, and the version's public state are all
  unchanged; an equivalent attempt via the alias "move" dance (delete +
  re-add elsewhere) fails at the delete step the same way.
- Unit: set/reassign/clear of the pin and both markers are audited service
  functions; a designation attempt on a non-public version fails with **no
  state change** (and no audit event beyond the recorded rejection); a
  non-maintainer identity is rejected fail-closed (the M8 tier via
  [07](07-operation-authorization-enforcement.md)'s table).

## Acceptance criteria

- [ ] `GET` of a project's bare root with a resolvable default redirects to
      the resolved version's canonical **effective-name** URL (D2's alias
      rule).
- [ ] Resolution follows pin → stable (set and public) → latest (pin, else
      computed highest public numeric) → computed numeric latest →
      **standalone fallback: the lexicographically smallest effective name
      among the public versions** (G2, consumed from 04's single ordering
      helper); a *derived* default pins nothing.
- [ ] **The automatic default is total over every nonempty public set:** a
      standalone-only project's bare root resolves (redirects to the
      standalone version's effective-name URL); the multiple-public-
      standalone case (e.g. `main` + `develop`) redirects to the
      lexicographically smallest effective name, deterministically; a public
      numeric release takes precedence over standalone labels; the
      pin/`stable`/`latest`-pin override the fallbacks; **404 only when the
      project has zero public versions** (bare root and `/docs/default/…`).
- [ ] Marker URLs **redirect (30x per gate G4 — proposed 307)** to the
      target's effective-name URL — never serve content at the marker URL —
      while `default`/root redirect behavior is unchanged; all three
      resolve through the same target resolution; the redirect target flows
      through [01](01-serving-publication-gating-and-version-enablement.md)'s
      membership gate (always landed at this plan's execution via 04's
      semantic edge).
- [ ] A designation attempt on a non-public version (`stable`, `latest`, or
      the independent pin) is **rejected with no state change**; selecting
      a marker never enables implicitly; no check is bypassed by the
      setting path.
- [ ] **A pin-protected version's alias cannot be deleted**: the attempt
      fails with the clearly-stated prevention, and the alias, designation,
      and public state are unchanged (explicit transition test above).
- [ ] **A pin-protected version cannot be manually disabled**: an attempt
      to disable a version holding a set `stable`/`latest` marker or the
      `default` pin **through
      [01](01-serving-publication-gating-and-version-enablement.md)'s
      toggle** fails with the clearly-stated prevention ("clear or
      reassign the marker first") and no state change — 01's toggle wired
      with the guard at **this plan's own landing** (D3's guarantee: a set
      marker always has a public target); the negative test is owned here,
      never 01's conditional acceptance.
- [ ] The marker/pin set-reassign-clear mutations are maintainer+staff
      tier, audited, and enforced through
      [07](07-operation-authorization-enforcement.md)'s operation table.

## Validation evidence to attach on execution

D4's and D3's amended resolutions (linked — including the user-confirmed
target-eligibility addition and the amended marker-redirect and
default-chain clauses); CI run link; the marker-storage representation
decision (D3's deferred detail); captured redirect/404 sequences, including
the standalone-fallback and multiple-public-standalone cases.
