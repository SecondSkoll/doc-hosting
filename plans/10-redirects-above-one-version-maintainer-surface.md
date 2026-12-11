# Plan 10 — Redirects above one version (maintainer surface)

## Status

Proposed — not implemented.

**Plan type:** Engineering. **Lineage:** formerly plan 07 (renumbered and
amended in the updated-requirements replan; the creation surface is widened
to the requirement-conforming actor — M7/A12 — the guard design is
unchanged).

## Traceability

**Requirements (updated):** CORE-CONF-13/13a/13b/13c (the outcome dimension
— a maintainer can add each named class of redirect), CORE-CONF-1a (the
root-shadow guard preserved).

**Register:** A12 (the actor dimension). **Legacy IDs:** SC-5, RC-3 (part) —
historical cross-reference only (the old assessment basis is a deleted
working-tree file; state at git `133a78f`).

## Background & evidence

- SC-5 (Partial): "Staff can create exact or prefix redirects, and a root
  move creates a root-level redirect" — verified: `create_redirect`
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
- CORE-CONF-13 (verbatim, `updated-requirements.md:44`): "A maintainer can
  easily add redirects to a project" — the staff-only creation surface of
  the prior plan text is amended to the requirement-conforming actor
  (M7): **maintainers of the project + staff** (A12).

## Decision gates

None. (The mutation tier is maintainers of the project + staff per M8,
recorded in [07](07-operation-authorization-enforcement.md)'s operation
table; the mutation joins the table at this plan's own landing — its tier
enforcement lands with its own service function, fail-closed when identity
cannot be resolved.)

## Goal & bounded outcome

**Maintainers of the project and staff** can create redirects whose sources
sit **above the single-version level** of a registered project root (for
example the project root itself, or a language segment), targeting paths
within or outside that root, without weakening the root-shadow guard for
arbitrary use. The outcome is bounded: the redesign admits a defined class
of project-scoped sources creatable by maintainers and staff; every other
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
3. **Creation surface (M7 — the requirement-conforming actor):** a
   **maintainer-facing adapter** joins the staff admin surface
   ([`admin.py:254–305`](../doc_hosting/registry/admin.py) keeps its
   staff-facing shape; a dashboard adapter for maintainers of the project
   is added), both calling the same service function (project convention).
   The mutation tier is maintainers of the project + staff via
   [07](07-operation-authorization-enforcement.md)'s operation table —
   enforced inside the service function at this plan's own landing,
   fail-closed for a non-member.
4. Interaction with the move machinery: `_rewrite_redirects_for_migration`
   (`:1909–1946`) and `_rewrite_redirects_for_layout` (`:1380–1453`) must
   rewrite these redirects like any other operator redirect of the project.

## Non-goals

- The default-version root redirect — [09](09-default-version-marker-redirects-and-root-redirect.md)
  owns that as a dedicated serving-layer mechanism; **this plan must preserve
  that mechanism** and never absorb it into the redirect store.
- Automatic redirect generation of any kind (no redirects are created except
  by an **explicit maintainer-or-staff action** or the existing
  migration/layout machinery — the actor is per M7/M8; the prohibition on
  *automatic* creation is unchanged).
- Changing resolution order, hop budget, or cache behavior.

## Proposed approach

Extend validation with a narrowly-scoped project-association requirement
(sources at/above the dimension boundary are legal only when the redirect
row carries the project whose root they shadow, matching the association the
adapters already write), keeping the generic guard intact for unassociated
sources. The maintainer-facing adapter authenticates the acting identity
and the service function enforces the maintainers-of-project + staff tier
(fail-closed). The exact rule shape is an engineering option settled at
review; both options under Scope item 2 are admissible if they meet every
acceptance criterion.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 03 — the membership model and authenticated maintainer surface that the maintainer-facing adapter and the maintainers-of-the-project tier enforce against (the tier cannot be enforced before membership exists).
- Ordering note: prerequisite **03** completes first (the membership model
  and authenticated maintainer surface the maintainer-facing adapter and
  the maintainers-of-the-project tier enforce against). Its tests never publish through the new
  surface; any publication-path fixture is **state-aware
  pre/post-[08](08-minimal-publish-credential-cutover.md)** with the
  recorded run stating which credential model applied. No coupled-landing mechanism of any kind exists (the [README](README.md)
  ordering contract).
- Coordination (soft): [09](09-default-version-marker-redirects-and-root-redirect.md)
  (mutual preservation: 09's mechanism stays out of the store; this plan's
  class stays out of 09's serving-layer branch);
  [07](07-operation-authorization-enforcement.md) (these mutations join its
  operation table with attribution — the standing rule);
  [22](22-transition-guide-rtd-migration.md) (its legacy-redirect procedure
  step documents creating this plan's redirect classes);
  [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)
  (its charter's redirect invariants cover the rewrite behavior).

## Affected components

`doc_hosting/registry/services.py` (validation + creation path + the tier
check), `doc_hosting/registry/admin.py` (staff adapter, unchanged in kind)
and [03](03-project-ownership-and-maintainer-model.md)'s authenticated
maintainer surface (the maintainer-facing adapter),
`doc_hosting/registry/admin.py` (staff surface, unchanged in kind), and
the maintainer-facing adapter authenticating through it, `tests/unit/`.

## Data model change & development-reset expectation

N/A — no schema change is required (`Redirect.project` exists,
[`models.py:158–164`](../doc_hosting/registry/models.py)); any storage
adjustment would be additive and is not currently proposed.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Fail closed: the exemption applies only to the defined class; everything
  else the guard rejects today stays rejected (regression tests must prove no
  widening). A non-member identity is rejected fail-closed with no redirect
  row created.
- Reserved namespaces (`api`, `manage`, `health`, `_registry`) stay forbidden
  as sources.
- Loop/hop protections unchanged: a new above-version redirect that would loop
  is still rejected at creation (`_ensure_no_redirect_loop`).
- All mutations audited (`redirect.created/updated/deleted` events exist)
  with actor attribution.

## Rollback

Per standing rule 1 (fail-closed rollback — see [README](README.md)): this
plan installs a **guard-widening change** (the exemption) plus a
**maintainer-authorization check** — a bare revert would either restore the
previous rejection set (safe) or, if only the tier check were reverted,
remove a fail-closed check on a public-facing mutation. The rollback is
exactly one of: **(a) retain the guards** — revert only non-guard commits,
keeping the exemption's regression tests and the tier check's negative tests
in place; or **(b) stop the affected mutation routes first** (explicit
operator action: disable the redirect-creation surfaces or stop the
service), revert, and **prove** with this plan's negative tests that a
non-member still cannot create a redirect and the guard still rejects
unassociated shadowing sources, before re-enabling. Validation changes are
behavior-only, so rollback otherwise restores the previous rejection set
without data implications.

## Testing plan

**Ordering note (state-aware):** these tests create redirect fixtures
through the publication-adjacent surfaces without exercising publish
credentials; any publication-path fixture is **state-aware
pre/post-[08](08-minimal-publish-credential-cutover.md)** with the recorded
run stating which applied. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- Unit: **a maintainer of the project** creates a redirect with source at
  the project root (and a partial-dimension path) targeting a versioned
  path — accepted, resolves with suffix preservation; audited. **Staff**
  can do the same (the existing surface keeps working).
- Unit (**M7's named outcomes — each asserted creatable by a maintainer**):
  a **version-level exact redirect** (`…/1.0` → `…/1.1`, CORE-CONF-13a); a
  **layout-change redirect** (CORE-CONF-13b); a **transition/legacy-class
  redirect** (an arbitrary exact/prefix redirect for URLs from a previous
  hosting/URL scheme, CORE-CONF-13c) — each created by a maintainer of the
  project through the maintainer-facing adapter.
- Unit: **a non-member cannot**: the same creations by an identity that is
  neither a maintainer of the project nor staff are rejected fail-closed
  with no redirect row created, audited.
- Unit: the same sources *without* the project association (or shadowing a
  *different* project's root) are rejected as today (409).
- Unit: loop/hop rules still reject a would-loop above-version redirect.
- Unit: migration/layout changes rewrite these redirects correctly
  (extend `tests/unit/test_root_migration.py`'s redirect-rewrite cases).
- Unit: [09](09-default-version-marker-redirects-and-root-redirect.md)'s
  serving-layer redirect is unaffected (no `Redirect` row appears for it).
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] **Maintainers of the project and staff** can create and manage
      redirects from sources at/above the project's version boundary, and
      they resolve per the existing exact/prefix rules — each named M7
      outcome (version-level exact, layout-change, transition/legacy class)
      asserted creatable by a maintainer.
- [ ] A non-member identity is rejected fail-closed with no redirect row
      created (the M8 tier, enforced at this plan's own landing).
- [ ] Every shadowing source outside the defined class is still rejected with
      the existing 409 behavior (no guard widening).
- [ ] Reserved namespaces remain rejected; loop/hop protections unchanged.
- [ ] The mutations are audited with actor attribution and survive
      migration/layout rewrites.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

CI run link; the review record of which engineering option was chosen; a
matrix of accepted/rejected sources and identities before vs. after.
