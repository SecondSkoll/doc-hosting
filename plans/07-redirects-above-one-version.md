# Plan 07 — Redirects above one version

## Status

Proposed — not implemented.

## Traceability

SC-5, RC-3 (part).

## Background & evidence

- SC-5 (Partial): "Staff can create exact or prefix redirects, and a root move
  creates a root-level redirect" — verified: `create_redirect`
  ([`services.py:857–892`](../doc_hosting/registry/services.py)), exact-first
  then longest-prefix resolution (`resolve_redirect`, `:750–790`), and
  migrations install an old-root prefix redirect (`run_root_migration`,
  `:1851–1865`). "Ordinary redirect creation rejects a source that shadows a
  registered project root, so this does not supply an arbitrary
  root-to-default-version rule" — verified: `_validate_redirect_paths`
  (`:793–812`) calls `_ensure_no_root_shadow` (`:815–834`), which rejects any
  exact source equal to a registered root and any prefix source that
  segment-prefixes one.
- The guard's `exclude_roots` parameter (`:818`, used by the layout/migration
  generated-redirect validators at `:1514–1516`, `:1763–1765`) shows the
  existing pattern for narrowly-scoped exceptions.

## Decision gates

None.

## Goal & bounded outcome

Staff can create redirects whose sources sit **above the single-version level**
of a registered project root (for example the project root itself, or a
language segment), targeting paths within or outside that root, without
weakening the root-shadow guard for arbitrary use. The outcome is bounded: the
redesign admits a defined class of staff-intended sources; every other
shadowing source is still rejected exactly as today.

## Scope

1. Define the allowed class precisely: sources at or above the registered
   root's dimension boundary (the root itself and any partial-dimension
   path) when the redirect is *scoped to that project* (a `project`
   association exists on `Redirect` today,
   [`models.py:158–164`](../doc_hosting/registry/models.py)).
2. Redesign the root-shadow check for that class (engineering options, none
   pre-chosen): a project-scoped exemption mirroring the existing
   `exclude_roots` pattern vs. a dedicated creation path with its own
   validation. Both must preserve: reserved-namespace rejection
   (`paths.RESERVED_SEGMENTS`), loop/hop protection
   (`_ensure_no_redirect_loop`, `:837–854`; `MAX_REDIRECT_HOPS`), the
   self-exclusion and suffix-preservation resolution rules, and the mutation
   cache invalidation (`invalidate_redirect_cache`).
3. Admin adapter: `RedirectAdmin` ([`admin.py:254–305`](../doc_hosting/registry/admin.py))
   gains the staff-facing creation of this class through the service function
   (thin-adapter convention).
4. Interaction with the move machinery: `_rewrite_redirects_for_migration`
   (`:1909–1946`) and `_rewrite_redirects_for_layout` (`:1380–1453`) must
   rewrite these redirects like any other operator redirect of the project.

## Non-goals

- The default-version root redirect — [06](06-default-version-and-root-redirect.md)
  owns that as a dedicated serving-layer mechanism; **this plan must preserve
  that mechanism** and never absorb it into the redirect store.
- Automatic redirect generation of any kind (no redirects are created except
  by explicit staff action or the existing migration/layout machinery).
- Changing resolution order, hop budget, or cache behavior.

## Proposed approach

Extend validation with a narrowly-scoped project-association requirement
(sources at/above the dimension boundary are legal only when the redirect
row carries the project whose root they shadow, matching the association the
admin already writes), keeping the generic guard intact for unassociated
sources. The exact rule shape is an engineering option settled at review; both
options under Scope item 2 are admissible if they meet every acceptance
criterion.

## Dependencies & coordination

- Hard dependencies: none.
- Coordination (soft): [06](06-default-version-and-root-redirect.md) (mutual
  preservation: 06's mechanism stays out of the store; 07's class stays out of
  06's serving-layer branch); [05](05-project-modification-authorization.md)
  (these mutations join its operation table with attribution).

## Affected components

`doc_hosting/registry/services.py` (validation + creation path),
`doc_hosting/registry/admin.py` (adapter), `tests/unit/`.

## Data model change & development-reset expectation

N/A — no schema change is required (`Redirect.project` exists,
[`models.py:158–164`](../doc_hosting/registry/models.py)); any storage adjustment
would be additive and is not currently proposed.

## Security considerations

- Fail closed: the exemption applies only to the defined class; everything
  else the guard rejects today stays rejected (regression tests must prove no
  widening).
- Reserved namespaces (`api`, `manage`, `health`, `_registry`) stay forbidden
  as sources.
- Loop/hop protections unchanged: a new above-version redirect that would loop
  is still rejected at creation (`_ensure_no_redirect_loop`).
- All mutations audited (`redirect.created/updated/deleted` events exist).

## Rollback

Revert the commits; validation changes are behavior-only, so rollback restores
the previous rejection set without data implications.

## Testing plan

- Unit: staff creates a redirect with source at the project root (and a
  partial-dimension path) targeting a versioned path — accepted, resolves with
  suffix preservation; audited.
- Unit: the same sources *without* the project association (or shadowing a
  *different* project's root) are rejected as today (409).
- Unit: loop/hop rules still reject a would-loop above-version redirect.
- Unit: migration/layout changes rewrite these redirects correctly
  (extend `tests/unit/test_root_migration.py`'s redirect-rewrite cases).
- Unit: [06](06-default-version-and-root-redirect.md)'s serving-layer redirect
  is unaffected (no `Redirect` row appears for it).
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] Staff can create and manage redirects from sources at/above the project's
      version boundary, and they resolve per the existing exact/prefix rules.
- [ ] Every shadowing source outside the defined class is still rejected with
      the existing 409 behavior (no guard widening).
- [ ] Reserved namespaces remain rejected; loop/hop protections unchanged.
- [ ] The mutations are audited and survive migration/layout rewrites.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

CI run link; the review record of which engineering option was chosen; a
matrix of accepted/rejected sources before vs. after.
