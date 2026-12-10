# Plan 16 — Multi-project repository publishing

## Status

Proposed — not implemented.

## Traceability

PB-4, RC-6 (part).

## Background & evidence

- PB-4 (Partial): "Separate roots and publisher `--root-path`/`--build-dir`
  options permit multiple invocations" — verified: `main`
  ([`scripts/publish.py:199+`](../scripts/publish.py)) accepts `--build-dir`
  (required) and `--root-path` (default `docs`); roots are per-project claims
  ([`models.py:34–72`](../doc_hosting/registry/models.py)). "The supplied
  workflow builds one fixed source and publishes once" — verified:
  [`.github/workflows/publish-docs.yaml:36–56`](../.github/workflows/publish-docs.yaml)
  builds `docs/` to a single dirhtml output and runs `scripts/publish.py`
  once with one root.

## Decision gates

None.

## Goal & bounded outcome

One repository can publish documentation for multiple projects in a single
workflow run: N (build source, build output, root path) pairs, each becoming
its own publication through the existing per-root publishing rules — today:
per-root claim + project secret; under D1/D6 (DECIDED): pre-claimed roots
([04](04-claim-authorization-and-approved-paths.md)) and bearer +
binding-scoped-CI-secret auth (after [05](05-project-modification-authorization.md)'s
cutover). Bounded: workflow/publisher orchestration only; no server-side
change (the API already treats each root independently).

## Scope

1. Workflow shape: how the pairs are declared in the workflow (a matrix, a
   list variable, or per-project blocks — engineering option settled at
   review) and how each pair maps onto `scripts/publish.py` invocations.
2. Per-project credentials: each root's publishing credential may differ;
   **every added secret enters only
   [05](05-project-modification-authorization.md)'s proven fail-closed
   environment boundary** (landed and passed before any additional
   credential is made available), and when
   [13](13-publish-triggers-on-merge-and-tag.md) has landed its stronger
   gate applies to every added secret (each new secret re-opens that
   gate's item 3 for review). Under
   [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)
   (DECIDED — not implemented, user-confirmed), publishing authenticates with
   the **deployment bearer token (kept)** plus a per-**binding**
   **repository-scoped CI secret**, which **replaces** the old per-project
   publishing secret — **not** a third credential (maintainers/staff manage
   bindings and rotation); each added binding's secret enters the same
   boundary
   identically. The old per-project secret's **removal is
   [05](05-project-modification-authorization.md)'s cutover** — greenfield
   work with no migration/backfill obligation — no application change is
   made here.
3. Failure isolation: one pair's publish failure must not silently skip the
   others; the workflow's failure reporting per pair is part of the design.
4. Optional input surface: the dispatch inputs (`root_path`, `language`,
   `version`) need defined behavior in a multi-project run (apply to all? to
   a matching pair? — review-recorded, not pre-chosen).

## Non-goals

- Any server-side multi-project concept — projects are already independent;
  this plan adds no schema, no API, no serving behavior.
- Custom build commands per pair — [17](17-custom-build-commands.md) (composes
  with this plan).
- PDF-per-project decisions — [11](11-pdf-publishing-and-serving.md)'s
  placement review should be aligned with the chosen workflow shape.
- The credential cutover and trigger automation —
  [05](05-project-modification-authorization.md)/
  [13](13-publish-triggers-on-merge-and-tag.md) (this plan consumes their
  outcome; it neither implements nor gates them).

## Proposed approach

Keep `scripts/publish.py` as the per-publication unit (it already handles one
root/build pair correctly) and orchestrate N invocations from the workflow
per the chosen declaration option. The publisher script needs at most
argument-passing adjustments; no behavioral change to its single-publish
semantics.

## Dependencies & coordination

- Hard dependencies: [05](05-project-modification-authorization.md) — **this
  plan lands exclusively after the group (post-cutover):** its added
  per-project publishing credentials enter **only** 05's proven, fail-closed
  environment-scoped secret boundary (permitted-ref deployment protection),
  which must have **landed and passed its own negative tests before any
  additional credential is made available** — a documented exposure can
  feed future hardening, but it can never satisfy this plan's
  credential-boundary acceptance. ([D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)'s
  credential model is consumed through 05; the direct references in this
  plan stand.)
- Coordination (soft): [11](11-pdf-publishing-and-serving.md) and
  [17](17-custom-build-commands.md) (the workflow shape hosts both — reviews
  align), [13](13-publish-triggers-on-merge-and-tag.md) (**when 13 has
  landed, its stronger full protected-ref gate is inherited** — each added
  secret re-opens that gate's item 3 for review; 13 itself lands after 05,
  so the final wiring uses the cutover pair).

## Affected components

`.github/workflows/publish-docs.yaml`, possibly `scripts/publish.py`
(argument plumbing only), `tests/unit/` (publisher unchanged ⇒ existing suite
covers it).

## Data model change & development-reset expectation

N/A — no schema change; each publication follows the existing per-root rules
and 01's membership contract unchanged.

## Security considerations

- Every added per-root (per-**binding**, under D6) secret enters **only**
  [05](05-project-modification-authorization.md)'s **proven**,
  fail-closed environment-scoped secret boundary — permitted-ref deployment
  protection that has landed and passed its own negative tests **before any
  additional credential is made available**: no PR, fork, or
  outside-permitted-ref run receives any of them — **neither the deployment
  bearer token nor any repo-scoped CI secret**. When
  [13](13-publish-triggers-on-merge-and-tag.md) has landed, its **stronger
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
(standing rule 1 not engaged — [05](05-project-modification-authorization.md)'s
proven environment boundary governs the credentials, with
[13](13-publish-triggers-on-merge-and-tag.md)'s stronger gate inherited
once landed; the revert never returns a credential to a weaker scope).

## Testing plan

**Rollout execution: after-group (exclusively post-cutover); stage-fixture
checks any time, non-gating.** The two
states are explicit and never conflated (the [README](README.md) rollout
contract):

- **Stage-fixture checks (non-gating, any time, optional):** workflow-shape
  dry runs — matrix/declaration rendering, per-pair failure-reporting shape,
  dispatch-input routing — against a disposable environment with the publish
  step **stubbed or recorded** (no real begin/finalize). These are
  preliminary evidence only; they certify nothing about publishing.
- **Gating integration exercise (actual deployment, this plan's
  acceptance — post-cutover only):** after
  [05](05-project-modification-authorization.md)'s verified cutover, a
  two-project repository fixture builds and publishes
  both roots in one workflow run **through the actual service**, each
  root's publication independently recorded — roots pre-claimed per
  [04](04-claim-authorization-and-approved-paths.md), the pair = bearer +
  binding-scoped CI secret per 05, and new versions **start disabled**,
  so the serving assertion follows an **explicit authorized enablement**
  (D2 rule 1) per version
  ([01](01-serving-publication-gating-and-version-enablement.md) has
  always landed — a group prerequisite). The run records the state and
  **the exact commit** exercised. **No publish
  assertion of this plan ever runs inside the deployment window** (the hold
  rejects every begin/finalize there) — this plan never lands there.
- **Credential-exposure boundary exercise (proven boundary, required —
  never an exposure-as-pass):** before the added per-project secrets are
  used, the run **proves** the boundary actually landed: post-05 (always
  true at this plan's landing), 05's environment-scoped permitted-ref rule
  on the manual-dispatch wiring **must pass** its negative cases (a
  PR/fork/outside-permitted-ref run receives **neither** the deployment
  bearer token **nor** any repo-scoped CI secret); **when
  [13](13-publish-triggers-on-merge-and-tag.md) has landed, its stronger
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
      exclusively post-cutover** (pre-claimed roots per
      [04](04-claim-authorization-and-approved-paths.md), the cutover
      credential pair, **explicit authorized enablement** per D2 rule 1
      before serving), with the state and the exact commit recorded —
      never before the group, never inside the deployment window.
- [ ] A failing pair is reported distinctly; other pairs' results are
      visible.
- [ ] **The credential-exposure boundary is proven, not recorded:**
      [05](05-project-modification-authorization.md)'s environment-scoped
      permitted-ref rule has landed and **passes** its negative cases
      before the added credentials are used (a PR/fork/
      outside-permitted-ref run receives neither publish credential); when
      [13](13-publish-triggers-on-merge-and-tag.md) has landed, its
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
