# doc-hosting Improvement Plans — Greenfield Planning Set

Maintainer-facing planning artifacts produced from
[`REQUIREMENTS_ASSESSMENT.md`](../REQUIREMENTS_ASSESSMENT.md) (the investigation
report on [`project-reqs.md`](../project-reqs.md)) and the user clarification
below. This directory is **planning documentation only**: it proposes work, it
does not perform it. No plan in this set has been implemented.

These artifacts deliberately live at the repository root in `plans/`, **not**
under `docs/` — `docs/` is the published Sphinx tree that
`.github/workflows/publish-docs.yaml` builds and publishes, and planning
material must not enter the served documentation.

## User clarification (binding, exact)

> "This project is not currently deployed. Disregard all legacy systems, and delete them where you can."

The orchestrator's scope rule: actual deletion is a separate, future
implementation task. Everything here is a **proposed plan**. The clarification
removes only the legacy-compatibility requirement; it does not authorize
automatic deletion of any data, and no repository file is deleted by creating
these plans.

## Greenfield baseline (replaces all migration/backfill assumptions)

- The service is **not deployed**: no production data, no production users, no
  external consumers to preserve.
- Development databases and MinIO buckets are disposable; schema and policy
  features land on fresh or manually reset state.
- **No historical migration, backfill, provenance-matching, or attestation flow
  is permitted in any plan.**
- Removals execute only as future, separately approved implementation tasks with
  verification evidence attached — never automatic deletion of live data.
- Current useful features are preserved. Path/layout moves
  (`PathMigration`/`LayoutChange`, resumable audited state machines with
  persisted `key_mapping`s — `models.py:187–278`) are **current code, not
  legacy**; plan `19` preserves them.

### Required development-reset paragraph

The following paragraph appears **verbatim** in plans `01`, `02`, `26`, and in
every plan whose data-model section is (or may be) schema-bearing. It is part of
the plan template's *Data model change & development-reset expectation* section.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Status legend

| Status | Meaning |
|---|---|
| `Proposed — not implemented` | A plan artifact. No code, workflow, test, or documentation change has been made for it. Execution requires separate approval. |
| `DECIDED — not implemented` | A decision record whose owner has resolved it (currently Michael P for D1–D6; D5 carries the measurement-first qualifier). The resolution is approved **future policy**, not a description of current implementation. |
| `OPEN` | Historical: a decision record with no chosen option (`Owner` `UNASSIGNED`, empty `Resolution`). No record is currently `OPEN`. |
| `aligned with D<n>` | A plan whose decision gate names a `DECIDED` record and whose text consumes that record's resolution. A planning statement only — it neither declares the plan unblocked nor approves it for execution. |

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
2. **Initial validation vs. implementation-gated revalidation.** Validation
   plans (`20`–`25`) distinguish: (i) **initial validation**, executable
   against the current baseline, recording the state that applied; and (ii)
   **implementation-gated revalidation**, a recorded exercise re-run after
   named plans land, **owned at the validating plan's landing and named with
   its rollout placement** (see the deployment-window contract below). A
   behavior owned by a plan is asserted **as that plan's own landing
   criteria** — never buried as another plan's non-blocking follow-up note.
   Safe future automation (trigger-driven publishing) lands only after the
   authorization and credential enforcement it depends on.

## Rollout: the deployment window and the release group `{04, 05}` (operational contract)

The semantic dependency graph (below) stays minimal: hard edges exist only
where a plan genuinely consumes another's landed machinery. **Rollout
sequencing is an operational release constraint, not additional DAG edges.**

**The release group.** [04](04-claim-authorization-and-approved-paths.md)
and [05](05-project-modification-authorization.md) are separately
reviewable atomic plans that **deploy as one coupled release**: `04`'s
guard commit deploys first inside the release, `05`'s cutover commit
deploys second. Between them is the **deployment window**, in which `04`'s
**interim publish hold** (every begin/finalize fails closed, service-layer,
durable across restart, liftable only by `05`'s verified cutover) is
active. The hold is an **engineering deployment proposal of this plan
set** (fail-closed by construction) — the user-approved changes are exactly
the recorded [D1](decisions/D1-approved-paths.md)/[D3](decisions/D3-latest-stable-definition.md)/[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)
clauses; no user chose this rollout mechanism, and it is not product
semantics (the service is not deployed). The group claims **no intermediate
production state**.

**Legitimate joint prerequisites (derived, not added edges):** the chain
`01 → 02 → 08 → 12` plus `03` (and decisions D1, D2, D6) completes before
the group — this follows from the semantic edges alone (`05` consumes
`12`'s stores, `12` consumes `08`, `08` consumes `01` and `02`, `04`/`05`
consume `03`), so the group's own tests have a working publication path to
cut over. **Nothing else gates the group.** Independently atomic work —
notably externally gated [27](27-readthedocs-deconfiguration.md)
(Read-the-Docs external confirmation) and infrastructure validation
[24](24-ingress-cdn-validation.md) (disposable ingress/CDN exercise) — is
**not** a cutover prerequisite.

**Window constraint (release rule, not DAG edges):** no publish-dependent
validation exercise runs **inside** the deployment window — between `04`'s
guard landing and `05`'s verified cutover, begin/finalize fail closed for
every caller, with **no test-only bypass**. Every other publish-dependent
exercise runs **before the group or after the group**, whichever its owner
records; there is **no requirement that all of them complete first**. Each
applicable validator carries a one-line `Rollout execution` annotation in
its Testing section; the classification table below is the maintained
inventory (author/manual blocking review — the checker verifies only its
mechanical consistency).

**Test-scope rules for the window and the group:**

1. **No full-suite pass is required at any intermediate window state.** The
   intermediate state is a deliberate deployment phase, not a supported
   test configuration.
2. `04`'s window testing is **isolated and hold-focused only** (its listed
   claim/hold negatives and serving-unchanged evidence). Its standalone
   acceptance is **draft-verified unit guard + joint-release evidence with
   `05`** — `04` is never marked complete before the joint release.
3. **The complete existing integration suite — the full suite as it exists
   at group-final: `tests/unit` plus the integration suite
   (`tests/integration/`), after `05`'s own new-pair migration of its
   legacy-credential fixtures and assertions (dashboard pre-claim, new pair
   against an approved source binding, safe non-reserved version label,
   explicit enablement before serving) — runs at group-final `05`** with the
   valid new pair, against a deployment the environment provides:
   publish-positive tests assert success again.
4. Existing publish-positive tests and shared fixtures are made
   **hold-aware** for the window via a **deployment-phase fixture switch**
   (engineering option): in the hold phase they assert the fail-closed
   behavior, in the cutover phase they assert success — the switch selects
   the deployed code phase at the **endpoints**; it never routes a caller
   around the guard, and no success assertion is silently dropped.
   Legacy-credential positive tests are **removed/replaced at `05`** with
   mapped new-pair equivalents (the final suite retains equivalent
   coverage, recorded per test). **No blanket skip/xfail hides a
   regression** anywhere.
5. **No rollback restores legacy publishing — as evidence or as an end
   state.** `04`'s rollback preserves the claims guards and the hold (rule
   1(a): retain the guards; rule 1(b): stop the affected mutation routes
   first, revert the defective commits, and prove with the negative tests
   that the guards still hold) — the mutation routes are **never re-enabled
   onto the legacy publishing path**; they stay stopped until `05`'s
   verified cutover provides the secure readiness. Serving is unaffected
   throughout, and **no publish-positive assertion is made in the window**
   — rollback evidence is negative-only.
6. **Verification honesty (verification-only plans especially):** an
   exercise runs against the state actually deployed and records what it
   finds — including failures and exposures as **documented findings**. No
   plan asserts a pass against a safeguard that does not exist at that
   state, no baseline evidence is fabricated or substituted, and no run
   from a later state is relabeled as baseline evidence. An unexercised
   legacy behavior is reported as a **gap**, never a gate.

**Rollout classification (maintained inventory — one row per plan; the
author/manual review of this table is a blocking recorded acceptance
check):**

| Plan | Rollout execution |
|---|---|
| `01, 02, 03, 08, 12` | **Group prerequisite** — completes before the window (legitimate joint prereq via semantic edges) |
| `04` | **Group-window isolated** — hold-focused tests only; no full-suite pass; draft unit guard + joint evidence, never falsely complete |
| `05` | **Group-final** — cutover + complete integration suite with the valid new pair |
| `13, 14, 15, 16, 17` | **After-group** (semantically ordered after `05` — `16`/`17` exclusively post-group: `16`'s added credentials and `17`'s custom-build job enter only `05`'s proven environment boundary, with `13`'s stronger gate inherited once landed) |
| `06, 09, 10, 11, 19, 20, 21, 23, 25` | **Before-group or after-group** — publish-dependent exercises where applicable (including `21`'s integration-suite run, which publishes through `scripts/publish.py`); **never inside the window**; the recorded run states which side applied — a run whose state mismatches the deployed suite is recorded as a finding, never a fabricated pass |
| `07, 18, 22, 24, 26, 27` | **Before-group or after-group** (never publishes or publish-external; never inside the window) — `22`: initial-baseline variant only against an actual pre-01 baseline (else recorded as explicitly unavailable — a reported gap, never fabricated), plus the state-aware integration exercise asserting the actual active policy, plus the owned after-group revalidation; `24`, `27`: explicitly **not** group gates |

## ID scheme

| Prefix | Origin | Count |
|---|---|---|
| `SV-1..6` | Assessment §1, Core serving and version behavior | 6 |
| `SC-1..6` | Assessment §2, Setup and project control | 6 |
| `PB-1..7` | Assessment §3, Publishing, onboarding, and automation | 7 |
| `RK-1..4` | Assessment, Risks and edge cases | 4 |
| `RC-1..6` | Assessment, Conclusion and recommendations | 6 |
| `OD-1..5` | Assessment open decisions (Limitations and Open Questions) → decision records `D1..D5` | 5 |
| `D6` | Derived decision (from `RK-3`/`RC-1`) — ownership and contributor-identity policy | 1 |
| `VG-1..6` | Assessment validation gaps (Limitations) | 6 |
| `GD-1..3` | Greenfield directive items from the user clarification | 3 |
| `01..27` | Plans in this set | 27 |

Greenfield directive items: `GD-1` legacy-registry importer stack removal
(plan `26`); `GD-2` Read the Docs deconfiguration (plan `27`); `GD-3`
no-backward-compatibility / development-reset rule (plans `01`, `02`, `26`, and
the template rule for every schema-changing plan).

## Plan template

Every plan file `01`–`27` contains these sections, in this order:

1. Title (`# Plan NN — …`)
2. `## Status` — always `Proposed — not implemented.` (with the
   `aligned with D<n>` annotation where the plan names a decision gate).
3. `## Traceability` — the `SV`/`SC`/`PB`/`RK`/`RC`/`GD` IDs the plan homes, or
   the `VG` ID it closes.
4. `## Background & evidence` — assessment quotes (or the user-directive quote
   for directive-driven plans `26`/`27`), plus live-verified `file:line` anchors.
5. `## Decision gates` — the decision records whose resolutions the plan
   consumes, or "None." A gate names what the DECIDED record fixes and what
   the plan consumes; it never declares the plan unblocked.
6. `## Goal & bounded outcome`
7. `## Scope`
8. `## Non-goals`
9. `## Proposed approach` — engineering options are flagged; no option that a
   decision record owns is pre-chosen.
10. `## Dependencies & coordination` — hard (blocking) and soft
    (non-blocking) edges.
11. `## Affected components`
12. `## Data model change & development-reset expectation` — schema impact, the
    verbatim reset paragraph where the plan is (or may be) schema-bearing, or an
    explicit `N/A`. Historical migration/backfill is never proposed.
13. `## Security considerations` — or explicit `N/A`. Plans `13`/`14` use the
    Authorization & secrets-exposure gate format.
14. `## Rollback` — conforms to standing rule 1 (fail-closed rollback).
15. `## Testing plan`
16. `## Acceptance criteria` — observable checkboxes.
17. `## Validation evidence to attach on execution`

## Decision template

Every decision record `D1`–`D6` (`decisions/`) contains these sections, in this
order (no Non-goals, Affected-components, or Testing sections):

1. Title (`# Dn — …`)
2. `## Status` — `OPEN.` while unresolved; `DECIDED — not implemented.` once
   resolved (D5: with the measurement-first qualifier). All six records are
   currently resolved.
3. `## Context & evidence`
4. `## Owner` — `UNASSIGNED.` while open; the deciding owner once resolved
   (currently Michael P for D1–D6).
5. `## Options` — assessment-derived only; lead-ins relabeled historical and
   options annotated **Chosen.** / **Superseded by the resolution.** once
   resolved.
6. `## Required output`
7. `## Blocks` — the plans gated on this record, annotated as original
   decision dependencies with their alignment state.
8. `## Resolution` — empty until a decision owner fills it; clause-labeled
   normative content (per the record's Required output) once resolved.

`D6` is labeled *derived from `RK-3`/`RC-1`*.

## Reading order

1. [Traceability index](000-traceability-index.md) — the exhaustive item → artifact map; nothing in
   the assessment is unmapped.
2. `decisions/D1`–`D6` — the six product decisions, all `DECIDED — not
   implemented` (owner: Michael P). Plans naming one of these in *Decision
   gates* consume its resolution; the gated plans were aligned in the
   plans-alignment update. The decisions deliberately declared no plan
   unblocked and no plan approved for execution — every plan remains
   `Proposed — not implemented`.
3. Plans in dependency order (see below): the no-dependency plans first, then
   each subsequent layer.

## Dependency graph (hard edges only — semantic)

Acyclic. Hard edges exist **only where a plan genuinely consumes another
plan's landed machinery or data**; rollout sequencing lives in the
deployment-window contract above, **not** in added edges.

- **Decisions:** no dependencies.
- **No-dependency plans:** `01, 07, 11, 18, 19, 20, 21, 22, 26, 27`.
- **Hard edges:**

  | Plan | Hard dependencies (blocking) | Why (consumption) |
  |---|---|---|
  | `02` | `01` | the switch flips the membership record 01 introduces |
  | `03` | `D6` | the identity/representation policy it models |
  | `04` | `D1`, `03` | the claim rule; the model membership is created through |
  | `05` | `D6`, `03`, `04`, `12` | the policy it enforces; the model; the dashboard-only claim state the cutover deletes publish-path claim machinery against; the binding/credential/claims stores it enforces against — **the cutover-group prerequisite, explicit here** |
  | `06` | `D3`, `D4`, `08` | the designation model; the language rule; the ordering helper/effective-name mapping/alias path |
  | `08` | `D2`, `01` | the schema policy; the membership contract and `enabled` state its finalize/tests use |
  | `08` | `02` | its opaque publication keys allocate **inside 02's staging namespace layout** — one prefix scheme, never two conflicting ones |
  | `09` | `08` | its effective-name switcher links and alias/shadowed-constant cases consume 08's landed mapping and serving behavior |
  | `10` | `D3`, `06` | the designation; the stored `stable` marker it reads |
  | `12` | `D2`, `08` | the mapping policy; the admission/alias/enablement machinery its enable-boundary assertions consume (it **adds** the envelope to 08's raw field) |
  | `13` | `05` | trigger automation builds on the cutover + environment-scoped manual wiring |
  | `14` | `12`, `13` | label resolution/recorded identity; the trigger boundary it extends |
  | `15` | `D2`, `01`, `06`, `12`, `14` | the lifecycle; the toggle; pin storage; recorded source-ref identity; discovery eligibility |
  | `16` | `05` | **exclusively post-group:** its added per-project credentials enter only 05's proven fail-closed environment boundary (landed and passed first — never a weaker one) |
  | `17` | `05` | **exclusively post-group (the same structure as `16`):** its custom-build command executes inside the publishing job that holds the credentials — the trust-variant acceptance can only be asserted inside 05's proven fail-closed environment boundary (landed and passed first); before it the credentials are repository secrets readable by any unprotected-branch workflow, so the acceptance cannot pass there; `13`'s stronger gate inherited once landed |
  | `23` | `11` | PDF publish validation exercises 11's landed machinery |
  | `24` | `19` | ingress validation runs the move runbook |
  | `25` | `D5` | the measurement-first policy |

- **Reference reading order** (one representative; the semantic DAG and the
  deployment-window contract — not this line — are normative): the
  no-dependency plans first, then `02, 03, 08, 23, 24, 25`, then `09, 12`,
  then `04, 06, 10`, then `05`, then `13, 16, 17`, then `14`, then `15`. The
  `{04, 05}` deployment group and the window constraint above govern live
  rollout regardless of reading order.
- **Structural checker (honest scope):** a validator script (kept outside
  the repository) reads the per-plan `Hard dependencies:` declarations and
  this table and verifies **mechanical consistency only**: every referenced
  ID exists; the graph is acyclic; per-plan declarations and this table
  agree **both directions**; the group priors hold (`05` depends on `04`
  and `12`; `04` depends only on `D1`, `03` — no frontier; nothing outside
  `{04, 05}` depends on `04`); and every plan's `Rollout execution`
  annotation matches the classification table above (window-isolated only
  `04`; group-final only `05`). It **does not** prove that any plan's
  landing criteria are executable — that remains the merged-document manual
  review, a blocking recorded acceptance check.
- **Coordination (non-blocking):** `06↔07` (dedicated default-version mechanism
  vs the general redirect store), `09↔10` (shared delivery surface for the
  switcher and banner), `06↔01` (default-version target must satisfy the
  publication contract; D3's pin protection also joins 01's enable/disable
  toggle once 06's marker storage lands), `26↔04`/`26↔05` (shared
  claim/services region),
  `26↔D1` (the `_registry` reserved-segment disposition is **decided** there —
  retained as defense-in-depth; plan 26 changes nothing about it),
  `27↔18` (this repo's RTD config vs downstream owners' RTD migration),
  `19↔02` (the move charter records the post-02 pointer-model semantics),
  `02↔08` (08's opaque publication keys allocate inside 02's staging
  namespace layout — the hard edge is recorded above: one prefix scheme,
  never two conflicting ones; never publicly servable),
  `13↔D6`/`16↔D6` (D6's publish-credential model — repository-scoped CI secret
  plus self-reported attestation recorded as claims, not cryptographic
  proof — with 13's environment-scoping gate retargeted onto it),
  `12↔D6` (authorised-repository bindings and the recorded self-reported
  claims),
  `05↔06`/`05↔10`/`05↔12`/`05↔14` (each new project-scoped mutation joins
  05's enforcement table as it lands — 05's standing rule — including D2 alias
  add/delete, D3 marker set/reassign/clear, and D6 binding/credential/approval
  mutations).

## The Publication-to-Served-Object Contract (v4)

Owned by plan `01`; restated verbatim by plan `02`. No plan in this set may
propose a membership channel other than the two below.

> An object served for project P at P's current live prefix is eligible **only** if its key is a member of the served-object set of a completed, enabled Publication of P. Membership is established exclusively by:
> (a) **Finalize path** — at finalize, the verified manifest of the completed UploadSession for that (project, language, version) is recorded as the publication's served-object membership;
> (b) **Move path** — a switched or completed PathMigration/LayoutChange carries membership through its `key_mapping` for source keys that were already members (moves **preserve** membership; they never **confer** it on copied stray keys). Membership transfers in the move's **switch** transaction: serving moves to the new root/prefix at the `switched` state, while the old-key delete phase can still fail or stay resumable.
> **There is no bootstrap, import, provenance-matching, or attestation channel.** The project is not deployed; pre-gate development data is reset or discarded by explicit developer action, never migrated. Serving never derives eligibility from object existence under a prefix.

## File inventory (35 files)

- `README.md` (this file), `000-traceability-index.md`
- `decisions/D1`–`D6` (6 decision records)
- `01`–`27` (27 plans)

See the [traceability index](000-traceability-index.md) for the exhaustive, bidirectional coverage map
between the assessment items and these artifacts.
