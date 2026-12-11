# doc-hosting Improvement Plans — Ordered Atomic Planning Set

Maintainer-facing planning artifacts covering
[`updated-requirements.md`](../updated-requirements.md) — the user-provided,
**sole requirements authority** (61 checkbox items: 43 Core / 13 High
value / 5 Long term) — plus three owner-approved clarifications (the
**15-minute interval** and the **notification contract**, recorded verbatim
in [D5](decisions/D5-rapid-serving-latency-target.md) and
[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md);
and the escalated same-origin ruling — **"Dedicated origins
(Recommended)"** — recorded in
[D7](decisions/D7-reader-identity-and-read-access-policy.md)/[41](41-read-access-gating-login-required-projects.md):
each login-protected project is served from an origin no other project's
content shares; public projects retain the shared-host path layouts of
CORE-FUNC-1 unchanged).
This directory is **planning documentation only**: it proposes work, it
does not perform it. No plan in this set has been implemented.

The former planning basis (the old requirements assessment) is **superseded
and deleted from the working tree** — no live link to it exists anywhere in
this set; where its item IDs are retained as historical cross-reference,
they are anchored to the deleted file's git state at `133a78f`, never to a
live path (A19).

These artifacts deliberately live at the repository root in `plans/`,
**not** under `docs/` — `docs/` is the published Sphinx tree that
`.github/workflows/publish-docs.yaml` builds and publishes, and planning
material must not enter the served documentation.

## User clarification (binding, exact)

> "This project is not currently deployed. Disregard all legacy systems, and delete them where you can."

The orchestrator's scope rule: actual deletion is a separate, future
implementation task. Everything here is a **proposed plan**. The
clarification removes only the legacy-compatibility requirement; it does
not authorize automatic deletion of any data, and no repository file is
deleted by creating these plans.

## Greenfield baseline (replaces all migration/backfill assumptions)

- The service is **not deployed**: no production data, no production users,
  no external consumers to preserve.
- Development databases and MinIO buckets are disposable; schema and policy
  features land on fresh or manually reset state.
- **No historical migration, backfill, provenance-matching, or attestation
  flow is permitted in any plan.**
- Removals execute only as future, separately approved implementation tasks with
  verification evidence attached — never automatic deletion of live data.
- Current useful features are preserved. Path/layout moves
  (`PathMigration`/`LayoutChange`, resumable audited state machines with
  persisted `key_mapping`s — `models.py:187–278`) are **current code, not
  legacy**; plan `30` preserves them.

### Required development-reset paragraph

The following paragraph appears **verbatim** in plans `01`, `02`, `39`, and in
every plan whose data-model section is (or may be) schema-bearing. It is part
of the plan template's *Data model change & development-reset expectation*
section.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Status legend

| Status | Meaning |
|---|---|
| `Proposed — not implemented` | A plan artifact. No code, workflow, test, or documentation change has been made for it. Execution requires separate approval. |
| `DECIDED — not implemented` | A decision record whose owner has resolved it (currently Michael P for D1–D6; D5 carries the measurement-first qualifier). The resolution is approved **future policy**, not a description of current implementation. |
| `PROPOSED — resolution drafted` | A new decision record (D7) whose resolution is drafted from mandatory requirement text, pending owner approval. |
| `aligned with D<n>` | A plan whose decision gate names a `DECIDED` record and whose text consumes that record's resolution. A planning statement only — it neither declares the plan unblocked nor approves it for execution. |

**Revision banner (§4.3 convention for amended records):** every
decision-record amendment carried in this replan is annotated **"Revision
proposed per the updated-requirements precedence — pending owner
approval"**. The updated requirements and the owner clarifications are the
authority; where they conflict with a record's originally-decided clauses,
the record is amended requirement-conforming and the superseded text is
retained only as annotated history. **Owner ratification gates *execution*
of the dependent plans, never their drafting or sequencing.**

## Standing rules (every plan inherits these)

1. **Fail-closed rollback.** A rollback must never restore a less-authorized
   or less-gated state while the affected routes remain available. A data
   reset is **never** the protection: the greenfield manual development reset
   disposes of disposable data but cannot remove a reverted open route or a
   reverted authorization check. Every plan whose landing installs a security
   guard (serving gates, claim gates, authorization checks, credential checks)
   specifies its rollback as exactly one of: **(a) retain the guards** —
   revert only non-guard commits, keeping the guard commits and their
   negative tests in place; or **(b) stop the affected mutation/serving
   routes first** (an explicit operator action: disable the routes or stop
   the service), then revert, then **prove** the old unauthorized/open path
   is still impossible with the plan's negative tests, then re-enable.
   Negative tests are the *evidence* of safety, never the protection itself.
   Partial rollback states never widen access.
2. **Initial validation vs. implementation-gated revalidation.** A behavior
   owned by a plan is asserted **as that plan's own landing criteria** —
   never buried as another plan's non-blocking follow-up note; validation
   plans re-run after named plans land, **owned at the validating plan**.
   Validation plans distinguish: (i) **initial validation**, executable
   against the current baseline, recording the state that applied; and
   (ii) **implementation-gated revalidation**, a recorded exercise re-run
   after named plans land. An unexercised behavior is reported as a
   **documented gap**, never fabricated or substituted; a baseline that no
   longer exists at execution is recorded as explicitly unavailable, and no
   run from a later state is relabeled as baseline evidence. Safe future
   automation (trigger-driven publishing) lands only after the
   authorization and credential enforcement it depends on.

## Ordering and atomicity contract

**Filename order = development order.** The plans are numbered `01`–`42` and
are *intended* to be developed in the order they are listed; a later plan
may be reviewed concurrently but lands after its prerequisites.

- **Hard dependencies always carry smaller numbers.** Every
  `Prerequisites (hard dependencies)` line in a plan references only
  smaller-numbered plans and decision records; the set of these lines
  forms a DAG (see the dependency table below). A plan is independently
  implementable **after its listed prerequisites** and independently
  validatable via its own acceptance criteria.
- **Atomic means:** one bounded deliverable per plan; no plan's acceptance
  assumes a later plan; **no plan defers outcome-essential tests or
  documentation to an independent plan** — tests and documentation essential
  to a plan's outcome are part of that plan's own landing.
- **No coupled-landing mechanism of any kind exists.** The former
  planning generation's grouped/window/hold contract was eliminated by
  decomposition: plan `06` is inert for every pre-existing root (the
  publish path is touched only by the approved-row rejection), plan `07`
  leaves publish credentials untouched, and plan `08` is one minimal
  switch that owns everything essential to its own truthful completion
  (see the historical change summary below).
- **Coordination notes never create hard edges.** Soft coordinations are
  recorded in the *Dependencies & coordination* sections; only the
  `Prerequisites (hard dependencies)` lines are edges.
- **Producer/consumer rule:** a producer plan emits durable, auditable
  events; the consumer plan (hard-depped on the producer) owns every
  consumption/notification assertion. Concrete instances: plan `20` emits
  durable refresh failure events and plan `21` (hard-depped on `20` and
  `08`) owns the notification assertions; **plans `02` and `08` own the
  durability of the finalize-failure and ①②③ rejection events they
  produce (written outside the rolled-back transaction — adversarial
  finding 8)**, consumed by `21`; plan `14`'s build-ready timestamp
  hook is a declared prerequisite of plan `36`'s approved-interval
  measurement; plan `28` posts through plan `21`'s channel mechanism (hard
  edge); plan `32`'s approval-concurrency test exercises plan `06`'s
  approval lock (hard edge — `08` not required, its own acceptance owns
  the publish-path race).

### Safe intermediate security states

- **After 01–05:** additive/schema landings on the current credential
  model — publishing under the legacy pair keeps working (state-aware
  tests record the state).
- **After 06 (approval flow):** every **pre-existing** root's security state
  is **identical to today's** — the legacy pair + claim-by-first-publish
  remain (named transitional state in
  [D1](decisions/D1-approved-paths.md)). The approval machinery works, but
  **no approved-path enforcement is claimed**; an unapproved path remains
  claimable exactly as today. Approval-created projects are born
  **unadoptable** (plan 06's guard: the legacy route rejects them with a
  distinct 403), so a newly approved root cannot be hijacked by another
  bearer-token holder before
  [08](08-minimal-publish-credential-cutover.md)'s cutover; such roots are
  publishable only after the cutover, under the new pair. Nothing is
  weakened; nothing is falsely asserted.
- **After 07 (authorization enforcement):** control-plane mutations gain
  fail-closed tiers; publish endpoints and credentials **untouched**
  (existing publish tests pass unmodified).
- **After 08 (cutover):** the single switch — before: legacy pair works;
  after: new pair only, legacy rejected, **approval guarantee live**
  (pending/rejected/never-requested roots all fail at route and service
  level), CI never creates roots. Pre-landing pending sessions are rejected
  via the generation marker (the greenfield reset disposes of them).
  Documentation, deploy helper, fixtures, and both suites match the new pair
  **at the same landing** — there is no doc-lag or fixture-lag window.
- **After 09–29:** feature/operations landings on the secured control
  plane; each keeps 08's guards intact (rollback sections say so).
- **41–42 (long term):** new gates default fail-closed; pre-landing posture
  is today's public serving — the LT sequence never weakens 01–08's
  guarantees. **41 after the dedicated-origins ruling:** the gate fails
  closed until the gated project's dedicated origin is proven
  ([24](24-tls-and-external-ingress-posture.md)/[30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)/[31](31-ingress-and-cdn-validation.md)'s
  separation criteria); public projects' shared paths are unchanged; no
  risk acceptance is recorded.

## Design gates: mandatory outcomes vs. proposed designs

**Mandatory outcomes** are explicit requirement text or the three
owner-approved clarifications. They are written into decision-record
amendments and plans **without** any retain-the-old-policy alternative;
nothing in this set offers to keep a contradicting decided clause.

**Design gates** are bounded, named details that the requirement text does
not dictate. Each gate carries a concrete **proposed** value (the owner
approves or adjusts it before the owning plan executes); a gate marked
**resolved** is resolved requirement-conforming (G2) or specified-as-planned
(G6). **Changing a gate's value never changes any plan's structure,
dependencies, or acceptance shape — only the gate's recorded value and the
tests that read it.**

| Gate | Status | Recorded value | Owning artifact(s) |
|---|---|---|---|
| G1 `latest` when unset | open (proposed) | Computed fallback: highest public numeric release (prereleases/standalone ineligible) | [D2](decisions/D2-versioning-schema-and-precedence.md); plans [04](04-versioning-schema-and-ordering.md)/[09](09-default-version-marker-redirects-and-root-redirect.md) |
| G2 `default` for standalone-only projects | **resolved-conforming** | The automatic default is mandatory and **total over every nonempty public set — including the language dimension**: pin → `stable` → `latest` pin → computed numeric `latest` → **bytewise-ascending standalone fallback**, and for the language half (D4-as-amended): default `en` → sole language → **bytewise-smallest language label** → 404 **only** when zero public versions exist (in any language); deterministic; **no recency assumption anywhere** | [D2](decisions/D2-versioning-schema-and-precedence.md)/[D3](decisions/D3-latest-stable-definition.md)/[D4](decisions/D4-default-language-selection.md) (amended); plans [04](04-versioning-schema-and-ordering.md)/[09](09-default-version-marker-redirects-and-root-redirect.md) |
| G3 New-major automation consent | open (proposed) | Dedicated per-project automation-approval setting (default **off**); **creating a regex rule does not consent** | [D2](decisions/D2-versioning-schema-and-precedence.md) rule 2; plans [15](15-regex-branch-tag-discovery.md)/[16](16-superseded-version-auto-disable.md) |
| G4 Marker redirect status class | open (proposed) | 307 (temporary), matching the existing default-redirect shape (alternative: 308) | Plan [09](09-default-version-marker-redirects-and-root-redirect.md) |
| G5 Banner reference | open (proposed) | Keyed to the `stable` designation by identity | Plan [12](12-non-default-version-banner.md) |
| G6 Refresh consumer shape | **resolved-specified** | The scheduled protected-ref polling consumer with the poll/claim/consume contract and the trusted-build split (plan 20); the control-plane-issued dispatch alternative is recorded as **rejected** (it would add an external server-side GitHub credential) | Plan [20](20-maintainer-refresh-retry-surface.md) |
| G7 Preview fork policy | open (proposed) | Fork PRs require the environment's required-reviewer approval before the trusted job runs | Plan [42](42-pr-preview-publishing-and-serving.md) |
| G8 Infrastructure/provider choices | open (proposed) | Recorded per plan **before** its validation exercise (HA topology, backup mechanism, alert transport, reconciliation scheduler, TLS ingress mechanism, benchmark environments/percentiles, retention bounds); only executed behavior is asserted | Plans [24](24-tls-and-external-ingress-posture.md)–[29](29-serving-integrity-reconciliation.md), [36](36-build-ready-to-publicly-served-benchmark.md), [37](37-configuration-span-exercise.md), [19](19-build-level-rollback-primitive.md), [20](20-maintainer-refresh-retry-surface.md) |

## ID scheme

| Prefix | Origin | Count |
|---|---|---|
| `CORE-FUNC-1..7`, `CORE-CONF-1..13c`, `CORE-AC-1..3`, `CORE-PERF-1..3`, `CORE-REL-1..6`, `CORE-SEC-1..4`, `CORE-ACC-1..2` | `updated-requirements.md` Core tier (61-item parse; nested rows lettered, e.g. `CORE-CONF-13a`) | 43 |
| `HV-FUNC-1..3a`, `HV-CONF-1..3a1`, `HV-REL-1..2` | `updated-requirements.md` High-value tier | 13 |
| `LT-1..2` (nested `LT-1a/1b/1b1`) | `updated-requirements.md` Long-term tier | 5 |
| `SV-1..6`, `SC-1..6`, `PB-1..7`, `RK-1..4`, `RC-1..6`, `OD-1..5`, `VG-1..6`, `GD-1..3` | The **old** assessment's item IDs — **historical cross-reference only** (the old basis is a deleted working-tree file; state at git `133a78f`) | 42 |
| `A1..A19` | The updated-requirements assessment's adjustment register | 19 |
| `D1..D7` | Decision records in this set | 7 |
| `01..42` | Plans in this set | 42 |

**The 61 updated-requirement IDs are the primary traceability currency.**
The legacy `SV/SC/PB/RK/RC/OD/VG/GD` IDs are retained as historical
cross-reference only — re-anchored to the deleted working-tree files'
git state at `133a78f`, never live-linked. Greenfield directive items:
`GD-1` legacy-registry importer stack removal (plan `39`); `GD-2` Read the
Docs deconfiguration (plan `40`); `GD-3` no-backward-compatibility /
development-reset rule (plans `01`, `02`, `39`, and the plan-template rule
for every schema-changing plan).

## Plan template

Every plan file `01`–`42` contains these sections, in this order:

1. Title (`# Plan NN — …`)
2. `## Status` — always `Proposed — not implemented.` (with the
   `aligned with D<n>` annotation where the plan names a decision gate),
   plus the **plan-type tag** (Engineering / Documentation / Validation /
   mixed) and the **lineage line** ("formerly plan NN" for renamed plans;
   "supersedes the … scope of old plan NN" for split plans; "new plan
   created in the updated-requirements replan" for created plans).
3. `## Traceability` — the **Requirements (updated)** line (the
   `CORE-*`/`HV-*`/`LT-*` IDs the plan homes or supports), any **Register**
   line (the `A`-items it discharges), and the legacy IDs as historical
   cross-reference.
4. `## Background & evidence` — requirement quotes and live-verified
   `file:line` anchors.
5. `## Decision gates` — the decision records whose resolutions the plan
   consumes, or "None." A gate names what the record fixes and what the
   plan consumes; it never declares the plan unblocked. Named design gates
   (G1–G8) are recorded here with their **mandatory vs. proposed**
   labeling.
6. `## Goal & bounded outcome`
7. `## Scope`
8. `## Non-goals`
9. `## Proposed approach` — engineering options are flagged; no option that a
   decision record owns is pre-chosen.
10. `## Dependencies & coordination` — the **`Prerequisites (hard
    dependencies)`** line (earlier numbers/records only — the parseable
    DAG edge declaration), the **ordering note** (state-aware
    pre/post-08 execution statements), and soft coordinations.
11. `## Affected components`
12. `## Data model change & development-reset expectation` — schema impact,
    the verbatim reset paragraph where the plan is (or may be)
    schema-bearing, or an explicit `N/A`. Historical migration/backfill is
    never proposed.
13. `## Security considerations` — or explicit `N/A`. Plans `14`/`15` use
    the Authorization & secrets-exposure gate format.
14. `## Rollback` — conforms to standing rule 1 (fail-closed rollback).
15. `## Testing plan`
16. `## Acceptance criteria` — observable checkboxes.
17. `## Validation evidence to attach on execution`

## Decision template

Every decision record `D1`–`D7` (`decisions/`) contains these sections, in
this order (no Non-goals, Affected-components, or Testing sections):

1. Title (`# Dn — …`)
2. `## Status` — `OPEN.` while unresolved; `DECIDED — not implemented.`
   once resolved (D5: with the measurement-first qualifier; D7:
   `PROPOSED — resolution drafted per the updated-requirements
   precedence`). **Amended records carry the §4.3 revision banner**
   ("Revision proposed per the updated-requirements precedence — pending
   owner approval") directly under Status.
3. `## Context & evidence`
4. `## Owner` — `UNASSIGNED.` while open; the deciding owner once resolved
   (currently Michael P for D1–D6).
5. `## Options` — assessment-derived only; lead-ins relabeled historical and
   options annotated **Chosen.** / **Superseded by the resolution.** /
   **Superseded by the amended resolution.** once resolved or amended.
6. `## Required output`
7. `## Blocks` — the plans gated on this record, annotated as original
   decision dependencies with their alignment state.
8. `## Resolution` — clause-labeled normative content (per the record's
   Required output); **superseded clauses are retained as annotated
   history, never silently deleted**; followups record promoted/assigned
   deferred details.

`D6` is labeled *derived from `RK-3`/`RC-1`*. `D7` is new (reader identity —
LT cluster).

## Reading order

1. [Traceability index](000-traceability-index.md) — the exhaustive
   61-requirement → artifact map; nothing from the requirements is
   unmapped.
2. `decisions/D1`–`D7` — the seven product decisions (D1–D6 `DECIDED —
   not implemented`, owner Michael P, carrying the §4.3 amendment banners;
   D7 `PROPOSED — resolution drafted`). Plans naming one of these in
   *Decision gates* consume its resolution. The decisions deliberately
   declare no plan unblocked and no plan approved for execution — every
   plan remains `Proposed — not implemented`.
3. Plans in filename order (`01`–`42`) — the development order; the
   dependency table below is the hard-edge DAG.

## Dependency graph (hard edges only — semantic)

Acyclic. Hard edges exist **only where a plan genuinely consumes another
plan's landed machinery, data, or durable events**; every hard edge points
to a smaller number. Filename order is a valid topological order of this
table.

- **Decisions:** no dependencies.
- **No-hard-dependency plans:** `01, 13, 22, 25, 27, 30, 39, 40`
  (placed by theme where soft coordinations are satisfiable).
- **Hard edges:**

  | Plan | Prerequisites (hard dependencies) | Why (consumption) |
  |---|---|---|
  | `02` | `01` | the switch flips the membership record 01 introduces |
  | `03` | `D6` | the identity/representation policy it models |
  | `04` | `D2`, `01`, `02`, `03` | the schema policy; the membership contract and `enabled` state its finalize/tests use; the staging namespace its opaque keys allocate into; 03's membership model — the alias tier's maintainers-of-the-project check |
  | `05` | `D2`, `04`, `03` | the mapping policy; the admission/alias/enablement machinery and the raw source field its envelope joins; 03's membership model — the rule/mapping/allow-rule CRUD tiers' checks |
  | `06` | `D1`, `03` | the approval rule; the membership model the approval transaction creates through |
  | `07` | `D6`, `03` | the tier policy; the identity model and attribution payloads it enforces with |
  | `08` | `05`, `06`, `07` | the binding/credential/claims store; the approval flow its denial references; the ③ approval action and tier helper its route integration consumes |
  | `09` | `D3`, `D4`, `04`, `03` | the designation model; the language rule; the ordering helper, total standalone ordering, and effective-name mapping its chain consumes; 03's membership model and maintainer surface — the designation adapters' tier |
  | `10` | `03` | 03's membership model and authenticated maintainer surface — the maintainers-of-the-project tier and the maintainer-facing adapter |
  | `11` | `04` | the effective-name API surface and alias-serving behavior its links rely on |
  | `12` | `D3`, `09`, `03` | the designation; the stored `stable` marker it reads; 03's membership model — the banner off-switch tier's check |
  | `14` | `08` | the cutover + environment-scoped wiring its automatic triggers extend |
  | `15` | `05`, `14` | label resolution/recorded identity; the trigger boundary its filter extends |
  | `16` | `D2`, `01`, `09`, `05`, `15` | the lifecycle; the toggle; pin storage; recorded source-ref identity; discovery eligibility |
  | `17` | `08` | added credentials enter only 08's proven fail-closed environment boundary |
  | `18` | `08` | the custom-build job runs only inside 08's proven environment boundary |
  | `19` | `02`, `07` | the pointer model it extends; the tier table its rollback action joins |
  | `20` | `05`, `07`, `14` | the source record; the tier; the protected-ref boundary its consumer runs inside |
  | `21` | `02`, `03`, `07`, `08`, `14`, `20` | the durable failure events of its producers — 02's finalize-failure event, 08's ①②③ rejection events (the adversarial review's finding 8: both written outside the rolled-back transaction), and 20's refresh events — plus 03's account profile + recipients, 07's tier for staff-side edits, and 14's workflow shape for the CI-build-failure report |
  | `23` | `01`, `02`, `09`, `16`, `19` | the four recovery scopes' prerequisite capabilities |
  | `24` | `03` | the routing negatives test 03's maintainer surface unreachable on the docs host, and the host-aware `/manage` mounting they ride on is 03's landed component work |
  | `26` | `24` | the multi-unit topology fronts the TLS ingress posture |
  | `28` | `21`, `27` | the approved channel mechanism it reuses; the signals it alerts on |
  | `29` | `01` | the membership + digests its report consumes |
  | `31` | `30`, `24` | the runbook it executes; the production origin separation whose landed control-plane/docs-host routing the separation negatives exercise (03 supplied transitively via 24) |
  | `32` | `06` | the approval action's advisory lock its concurrency test exercises (08 not required — reasoning recorded in 32) |
  | `33` | `08` | the migrated suite (08's landing scope) it executes |
  | `34` | `11`, `12` | the landed injected components its stack acceptance asserts alongside |
  | `35` | `13` | the enable setting, wiring, and affordance it exercises |
  | `36` | `D5`, `14`, `16` | the owner-approved interval; the build-ready/begin timestamp hook it cannot measure without; 16's approved-stream auto-enable — the workload's successor class |
  | `37` | `D5`, `05`, `04`, `01`, `09`, `14`, `16` | the human-inclusive journey's boundary (every step it times has a named owner); scenario (a)'s machinery — 16's approved-stream auto-enable, 14's automatic publishing with its build-ready signal |
  | `38` | `05`, `06`, `08` | the bindings, approval model, and credential pair its provisioning uses |
  | `41` | `07`, `24`, `30`, `31`, `D7` | the tier table; the reader-identity policy; and the origin-separation owners (24's TLS/routing posture, 30's multi-domain runbook, 31's executed routing validation) — the gate fails closed until the dedicated gated-content origin's routing/TLS are proven |
  | `42` | `05`, `07`, `11`, `12`, `14` | the source record; the tier; the surfaces whose exclusions it asserts; the protected boundary its trusted job runs inside |

- **Structural checker (honest scope):** a validator script (kept outside
  the repository) parses each plan's `Prerequisites (hard dependencies)`
  declaration and this table and verifies **mechanical consistency only**:
  the table and the per-plan declarations agree **row-for-row in both
  directions** (every table row's dependency set equals its plan's
  declared `Prerequisites`, every declared set has its table row, and the
  no-dependency list below partitions exactly the remainder); every
  referenced ID exists; the graph is acyclic; every hard dependency
  has a strictly smaller plan number; filename order is a valid
  topological order; the consumer→producer edges (21→{20, 08}),
  measurement-anchor edges (36→14), shared-infrastructure edges (28→21),
  behavior-verification edges (32→06), and scenario-machinery edges
  (37→{14, 16}) are declared; and no plan's
  acceptance references a later plan's behavior. It **does not** prove
  that any plan's landing criteria are executable — that remains the
  merged-document manual review, a blocking recorded acceptance check.
- **Coordination (non-blocking, never edges):** `09↔10` (the dedicated
  default mechanism vs the general redirect store), `11↔12` (shared
  delivery surface), `09↔01` (target eligibility per the contract; D3's
  pin protection joins 01's toggle), `39↔06`/`39↔08` (shared claim/services
  region), `40↔22` (this repo's RTD config vs the downstream guide),
  `30↔02` (the charter records post-02 move semantics), `02↔04` (04's
  opaque keys allocate inside 02's staging namespace — the hard edge is
  recorded in the table), `14↔D6`/`17↔D6` (the publish-credential model,
  with 14's environment scoping retargeted onto it), `05↔D6` (bindings and
  recorded claims), `07`'s standing rule (each new project-scoped mutation
  joins the operation table as its plan lands).

## The Publication-to-Served-Object Contract (v4)

Owned by plan `01`; restated verbatim by plan `02`. No plan in this set may
propose a membership channel other than the two below.

> An object served for project P at P's current live prefix is eligible **only** if its key is a member of the served-object set of a completed, enabled Publication of P. Membership is established exclusively by:
> (a) **Finalize path** — at finalize, the verified manifest of the completed UploadSession for that (project, language, version) is recorded as the publication's served-object membership;
> (b) **Move path** — a switched or completed PathMigration/LayoutChange carries membership through its `key_mapping` for source keys that were already members (moves **preserve** membership; they never **confer** it on copied stray keys). Membership transfers in the move's **switch** transaction: serving moves to the new root/prefix at the `switched` state, while the old-key delete phase can still fail or stay resumable.
> **There is no bootstrap, import, provenance-matching, or attestation channel.** The project is not deployed; pre-gate development data is reset or discarded by explicit developer action, never migrated. Serving never derives eligibility from object existence under a prefix.

## Change summary (updated-requirements replan)

This replan restructured the planning set from 35 artifacts to **51**
(README, traceability index, 7 decision records D1–D7, 42 plans) to cover
the 61 updated requirements and the A1–A19 adjustment register. The full
lineage map — every old artifact's disposition and every new artifact's
source — is the [traceability index](000-traceability-index.md)'s
normative lineage section.

**Historical notes (explicitly labeled; these mechanisms no longer exist
in this set):** the former `{04, 05}` **release group** and its
**deployment window** (the interim publish hold, hold-aware fixture
switch, and rollout classification table of the previous planning
generation) were **removed** — decomposed into the inert plan `06`, the
publish-neutral plan `07`, and the single minimal switch plan `08`
(whose own text records its indivisibility justification). The
revision-2 separate credential-documentation and integration-suite
migration plans were folded into `08` and removed as separate files. The
old plans `04` and `05` were split and retired (their scopes live in
`06`/`07`/`08`). The former per-project notification webhook override
concept is eliminated by the owner ruling (single configured channel; no
maintainer-controlled outbound URL exists anywhere).

## File inventory (51 artifacts)

- `README.md` (this file), `000-traceability-index.md`
- `decisions/D1`–`D7` (7 decision records)
- `01`–`42` (42 plans)

See the [traceability index](000-traceability-index.md) for the exhaustive,
bidirectional coverage map between the 61 requirements and these
artifacts.
