# Plan 17 — Multi-project repository publishing

## Status

Proposed — not implemented.

**Plan type:** Engineering. **Lineage:** formerly plan 16 (renumbered in the
updated-requirements replan; content unchanged, boundary references
re-pointed).

## Traceability

**Requirements (updated):** CORE-CONF-8, CORE-CONF-10; supports
CORE-SEC-1 (per-binding credentials inside the proven boundary).

**Legacy IDs:** PB-4, RC-6 (part) — historical cross-reference only (the
old assessment basis is a deleted working-tree file; state at git
`133a78f`).

## Background & evidence

- PB-4 (Partial): "Separate roots and publisher `--root-path`/`--build-dir`
  options permit multiple invocations" — verified: `main`
  ([`scripts/publish.py:199+`](../scripts/publish.py)) accepts `--build-dir`
  (required) and `--root-path` (default `docs`); roots are per-project
  claims ([`models.py:34–72`](../doc_hosting/registry/models.py)). "The supplied
  workflow builds one fixed source and publishes once" — verified:
  [`.github/workflows/publish-docs.yaml:36–56`](../.github/workflows/publish-docs.yaml)
  builds `docs/` to a single dirhtml output and runs `scripts/publish.py`
  once with one root.

## Decision gates

None.

## Goal & bounded outcome

One repository can publish documentation for multiple projects in a single
workflow run: N (build source, build output, root path) pairs, each becoming
its own publication through the existing per-root publishing rules —
post-[08](08-minimal-publish-credential-cutover.md): roots approved through
[06](06-project-registration-and-approval-flow.md)'s approval flow and the
bearer + binding-scoped-CI-secret pair. Bounded: workflow/publisher
orchestration only; no server-side change (the API already treats each root
independently).

## Scope

1. Workflow shape: how the pairs are declared in the workflow (a matrix, a
   list variable, or per-project blocks — engineering option settled at
   review) and how each pair maps onto `scripts/publish.py` invocations.
2. Per-project credentials: each root's publishing credential may differ;
   **every added secret enters only
   [08](08-minimal-publish-credential-cutover.md)'s proven fail-closed
   environment boundary** (landed and passed before any additional
   credential is made available), and when
   [14](14-publish-triggers-on-merge-and-tag.md) has landed its stronger
   gate applies to every added secret (each new secret re-opens that
   gate's item 3 for review). Under
   [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)
   (DECIDED — not implemented, amended, user-confirmed), publishing
   authenticates with the **deployment bearer token (kept)** plus a
   per-**binding** **repository-scoped CI secret**, which **replaces** the
   old per-project publishing secret — **not** a third credential
   (maintainers/staff manage bindings and rotation); each added binding's
   secret enters the same boundary identically. The old per-project secret's
   **removal is [08](08-minimal-publish-credential-cutover.md)'s cutover**
   — greenfield work with no migration/backfill obligation — no application
   change is made here.
3. Failure isolation: one pair's publish failure must not silently skip the
   others; the workflow's failure reporting per pair is part of the design.
4. Optional input surface: the dispatch inputs (`root_path`, `language`,
   `version`) need defined behavior in a multi-project run (apply to all? to
   a matching pair? — review-recorded, not pre-chosen).

## Non-goals

- Any server-side multi-project concept — projects are already independent;
  this plan adds no schema, no API, no serving behavior.
- Custom build commands per pair — [18](18-custom-build-commands.md) (composes
  with this plan).
- PDF-per-project decisions — [13](13-pdf-publishing-serving-and-reader-affordance.md)'s
  placement review should be aligned with the chosen workflow shape.
- The credential cutover and trigger automation —
  [08](08-minimal-publish-credential-cutover.md)/
  [14](14-publish-triggers-on-merge-and-tag.md) (this plan consumes their
  outcome; it neither implements nor gates them).

## Proposed approach

Keep `scripts/publish.py` as the per-publication unit (it already handles one
root/build pair correctly) and orchestrate N invocations from the workflow
per the chosen declaration option. The publisher script needs at most
argument-passing adjustments; no behavioral change to its single-publish
semantics.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 08 — added credentials enter only its proven fail-closed environment boundary.
- Ordering note: prerequisite 08 completes first; the gating integration
  exercise publishes through the actual service with the cutover pair, the
  [06](06-project-registration-and-approval-flow.md) approval flow, and the
  D2-rule-1 explicit enablement — the recorded run states the exact commit.
  No coupled-landing mechanism of any kind exists (the
  [README](README.md) ordering contract).
- Coordination (soft): [13](13-pdf-publishing-serving-and-reader-affordance.md) and
  [18](18-custom-build-commands.md) (the workflow shape hosts both — reviews
  align), [14](14-publish-triggers-on-merge-and-tag.md) (**when 14 has
  landed, its stronger full protected-ref gate is inherited** — each added
  secret re-opens that gate's item 3 for review).

## Affected components

`.github/workflows/publish-docs.yaml`, possibly `scripts/publish.py`
(argument plumbing only), `tests/unit/` (publisher unchanged ⇒ existing suite
covers it).

## Data model change & development-reset expectation

N/A — no schema change; each publication follows the existing per-root rules
and 01's membership contract unchanged.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Every added per-root (per-**binding**, under D6) secret enters **only**
  [08](08-minimal-publish-credential-cutover.md)'s **proven**,
  fail-closed environment-scoped secret boundary — permitted-ref deployment
  protection that has landed and passed its own negative tests **before any
  additional credential is made available**: no PR, fork, or
  outside-permitted-ref run receives any of them — **neither the deployment
  bearer token nor any repo-scoped CI secret**. When
  [14](14-publish-triggers-on-merge-and-tag.md) has landed, its **stronger
  full protected-ref gate is inherited** (each added secret re-opens that
  gate's item 3 for review). A documented exposure elsewhere is evidence
  for hardening; it never satisfies this plan's boundary.
- Per-pair failure reporting must not leak secrets (standard GitHub masking
  applies; no custom logging of credential values).
- Nested-root and shadow rules apply per pair exactly as today (server-side,
  unchanged).

## Rollback

Revert the workflow commit; single-project publishing (current behavior)
remains intact. No data implications; no guards installed by this plan
(standing rule 1 not engaged — [08](08-minimal-publish-credential-cutover.md)'s
proven environment boundary governs the credentials, with
[14](14-publish-triggers-on-merge-and-tag.md)'s stronger gate inherited
once landed; the revert never returns a credential to a weaker scope).

## Testing plan

**Ordering note (state-aware):** the two states are explicit and never
conflated — No coupled-landing mechanism of any kind exists (the
[README](README.md) ordering contract):

- **Stage-fixture checks (non-gating, any time, optional):** workflow-shape
  dry runs — matrix/declaration rendering, per-pair failure-reporting shape,
  dispatch-input routing — against a disposable environment with the publish
  step **stubbed or recorded** (no real begin/finalize). These are
  preliminary evidence only; they certify nothing about publishing.
- **Gating integration exercise (actual deployment, this plan's
  acceptance — post-08 only):** a two-project repository fixture builds and
  publishes both roots in one workflow run **through the actual service**,
  each root's publication independently recorded — roots pre-approved per
  [06](06-project-registration-and-approval-flow.md), the pair = bearer +
  binding-scoped CI secret per 08, and new versions **start disabled**, so
  the serving assertion follows an **explicit authorized enablement** (D2
  rule 1) per version. The run records the state and **the exact commit**
  exercised.
- **Credential-exposure boundary exercise (proven boundary, required —
  never an exposure-as-pass):** before the added per-project secrets are
  used, the run **proves** the boundary actually landed: post-08 (always
  true at this plan's landing), the environment-scoped permitted-ref rule
  on the manual-dispatch wiring **must pass** its negative cases (a
  PR/fork/outside-permitted-ref run receives **neither** the deployment
  bearer token **nor** any repo-scoped CI secret); **when
  [14](14-publish-triggers-on-merge-and-tag.md) has landed, its stronger
  full protected-ref gate is inherited and must pass** the same assertion
  for the automatic triggers. This plan never treats a documented exposure
  as satisfying this acceptance, and it never adds a credential into a
  weaker boundary.
- Workflow-level: one pair fails (e.g., bad credential) ⇒ the run reports that
  pair's failure without hiding the other's outcome; no partial silent
  skips.
- The dispatch-input behavior matches the review-recorded decision.
- Unit suite green (`uv run pytest tests/unit`) — no server change expected.

## Acceptance criteria

- [ ] One workflow run publishes documentation for multiple declared
      (build, root) pairs, each **recorded** at its own root — **executed
      exclusively post-[08](08-minimal-publish-credential-cutover.md)** (roots
      pre-approved per [06](06-project-registration-and-approval-flow.md),
      the cutover credential pair, **explicit authorized enablement** per D2
      rule 1 before serving), with the state and the exact commit recorded.
- [ ] A failing pair is reported distinctly; other pairs' results are
      visible.
- [ ] **The credential-exposure boundary is proven, not recorded:**
      [08](08-minimal-publish-credential-cutover.md)'s environment-scoped
      permitted-ref rule has landed and **passes** its negative cases before
      the added credentials are used (a PR/fork/
      outside-permitted-ref run receives neither publish credential); when
      [14](14-publish-triggers-on-merge-and-tag.md) has landed, its
      stronger full gate passes the same assertion. No credential is added
      into a weaker boundary, and no documented exposure is accepted as
      satisfying this criterion.
- [ ] Any stage-fixture dry runs are recorded as **non-gating**
      preliminary evidence — never folded into the gating exercise's
      certification.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The declaration-shape decision record; workflow run evidence for the
multi-project fixture and the failure-isolation case; the dispatch-input
behavior note.
