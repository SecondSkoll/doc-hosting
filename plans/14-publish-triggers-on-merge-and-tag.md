# Plan 14 — Publish triggers on merge and tag

## Status

Proposed — not implemented.

**Plan type:** Engineering. **Lineage:** formerly plan 13 (renumbered and
amended in the updated-requirements replan; the interval hook is the M4
addition).

## Traceability

**Requirements (updated):** CORE-FUNC-4, CORE-PERF-2 (the trigger wiring +
the timestamp hook the 15-minute measurement consumes), CORE-SEC-1,
HV-CONF-3; supports CORE-CONF-4 (the merge/tag trigger half of connecting
refs), HV-FUNC-1 (the automation carrying regex-selected refs).

**Register:** A6-adjacent (the build-ready timestamp hook; D5-as-amended's
interval). **Legacy IDs:** PB-1, RC-5 (part) — historical cross-reference
only (the old assessment basis is a deleted working-tree file; state at git
`133a78f`).

## Background & evidence

- PB-1 (Partial): "The docs workflow builds before publishing, but has **only**
  a manual `workflow_dispatch` trigger"
  ([`.github/workflows/publish-docs.yaml:3–14`](../.github/workflows/publish-docs.yaml)
  — verified: `on: workflow_dispatch` with version/language/root_path inputs;
  build+publish steps `:33–56`). "The `main`-push test workflow is not a
  docs-publish trigger" — verified:
  [`.github/workflows/test.yaml:3–7`](../.github/workflows/test.yaml) runs
  tests only.
- The workflow publishes with repository secrets `DOC_HOSTING_API_TOKEN` and
  `DOC_HOSTING_PROJECT_SECRET` and variable `DOC_HOSTING_API_URL`
  (`publish-docs.yaml:40–50`); the API token is the deployment-wide publish
  bearer (`APP_PUBLISH_TOKEN` deployment value, verified at
  [`server.py:135–144`](../doc_hosting/server.py)).
- **Why repository secrets cannot be the boundary (verified exposure):** the
  credentials above are repository-level secrets. GitHub supplies repository
  secrets to `push` runs on **any** branch (including unprotected branches
  carrying a newly added workflow file), to same-repository `pull_request`
  runs (which execute the PR's own workflow version), and to
  `workflow_dispatch` on any ref. Any collaborator who can push an
  unprotected branch can therefore add a workflow file that reads the
  deployment-wide bearer token. This plan's gate exists to close exactly
  that exposure; it is a **requirement to be satisfied and evidenced at
  execution**, not a claim that any configuration exists today. (Post-
  [08](08-minimal-publish-credential-cutover.md), the cutover pair is
  already environment-scoped by 08's minimal manual-dispatch wiring; this
  plan extends that scoping to the automatic triggers.)

## Decision gates

None. (Branch/tag → version *labels* come from
[05](05-branch-tag-version-mapping.md), which has **always already landed**
when this plan executes: this plan hard-depends on
[08](08-minimal-publish-credential-cutover.md), whose prerequisite chain
(`01 → 02 → 04 → 05`) puts 05 before 08 — **there is no pre-05 mode**. The
current default-label behavior — tag name or `latest`, with the
`--version` input override — is **historical snapshot evidence of the
pre-alignment baseline only**, never a reachable state of this plan, and the
reserved `latest` marker is not a servable label once
[04](04-versioning-schema-and-ordering.md) has landed.)
[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)
(DECIDED — not implemented, amended) fixes the publish-auth model this plan
wires credentials for: **CI-only publishing** (GitHub Actions initially; no
direct human publishes — a `workflow_dispatch` run is still a CI run),
authenticated with the **deployment bearer token (kept)** plus a
**repository-scoped CI secret** — which **replaces** the old per-project
publishing secret (`project_secret`); it is **not** a third credential —
plus **self-reported attestation** recorded as **claims, not cryptographic
proof**. D2-as-amended (rule 2, gate G3): with a project's
**automation-approval setting on**, protected schema-matching new majors may
auto-enable; with it off (or no rule), the first version of a new major
stream requires manual enablement — this plan's protected-boundary negatives
are unaffected by the setting.

## Goal & bounded outcome

Pushes/merges to a configured branch and pushes of configured tags
automatically build and publish documentation through the supplied workflow —
restricted to a **protected-ref boundary enforced by repository protection
rules/rulesets** (which can match patterns, so newly created refs can be
inside it), with mandatory environment-scoped secrets, workflow-input change
control, and a secrets-availability policy, proven by negative tests. Bounded:
trigger wiring + trust-boundary gate + the **interval timestamp hook (M4)**;
discovery of *new* refs is [15](15-regex-branch-tag-discovery.md)'s. **This
plan lands after [08](08-minimal-publish-credential-cutover.md)'s credential
cutover (hard dependency): safe future automation exists only after the
authorization and credential enforcement it wires for. The cutover pair
(bearer + binding CI secret) is already environment-scoped by 08's minimal
manual-dispatch wiring — this plan adds the automatic triggers and extends
that existing scoping to the trigger boundary below; it never re-scopes into
repository secrets, and its negative tests assert against the final pair.**

**Interval hook (M4):** the trigger/publish path records the
control-plane timestamps
[36](36-build-ready-to-publicly-served-benchmark.md) needs — publish begin
accepted, upload complete, finalize success, and first servable — plus the
**build-ready event whose transport is the CI run record**: the workflow
run's own recorded timestamps (the run's build-step completion time)
**carried on the run record**; the control-plane timestamps are recorded
additively on the session/publication metadata (a bounded schema addition
on fresh state), and `scripts/publish.py` is **unchanged** (the run-record
route requires no publisher change — adversarial finding 7's contradiction
resolved: no "publisher records build-ready" claim survives, only the
run-record transport). **"Build ready" is never equated with
begin-accepted** (the §0.2 owner-approved interval: the 15-minute clock
starts at build ready — the run record's build completion — and includes
pickup/queue, upload, processing, and public availability).
**[36](36-build-ready-to-publicly-served-benchmark.md) hard-depends on
this hook.**

## Proposed approach

Extend `publish-docs.yaml`'s `on:` block with `push` targets for branches and
tags inside the protected-ref boundary (exact YAML shape is an engineering
option; workflow `branches`/`tags` filters may act as a fast path, but the
authoritative boundary is the protection configuration in the gate below).
**No `pull_request` trigger is added to the publish workflow:** PR runs never
reach the publish job (pull-request validation stays in the test workflow).
Label resolution runs through [05](05-branch-tag-version-mapping.md)'s
**landed** mapping (05 precedes 08 via the prerequisite chain; no pre-05
default-label state exists here). Publish steps stay as they are
(dirhtml build → manifest upload → finalize), under the cutover pair,
environment-scoped per the gate below. The interval hook records the five
timestamps above at the points they occur (build-ready by the CI-side
tooling; the rest by the publish path) — additive recording, no behavior
change.

## Authorization & secrets-exposure gate (required format for this plan)

1. **Eligible-triggering-ref boundary (protected-ref rules, not a name
   enumeration):** publishing may be triggered only by refs inside a
   repository protection-rule/ruleset boundary — rules that can match
   **patterns** (protected branch patterns, protected tag patterns), so that
   [15](15-regex-branch-tag-discovery.md)'s regex can select **newly created**
   refs inside the boundary without changing an enumeration. The concrete
   ruleset definition (which patterns, which rules) is review-recorded and
   attached as configuration evidence at execution; nothing outside the
   boundary publishes — including look-alike refs and manually named refs.
   **This item extends — never first-establishes — the credential secret
   boundary:** [08](08-minimal-publish-credential-cutover.md)'s landing
   already established the fail-closed permitted-ref rule on the
   environment-scoped manual-dispatch credentials (with outside-ref,
   unprotected-branch, and fork negatives); this item applies the same
   boundary to the **automatic** triggers.
2. **Change control on workflow/build inputs:** evidence that the workflow
   file, its build inputs, **and the protection configuration itself** cannot
   be altered from unprotected refs to affect protected-trigger publishing —
   branch/tag protection rules and CODEOWNERS-style review requirements over
   `.github/workflows/`, the build entry points, and the ruleset definitions,
   captured as configuration evidence at execution time.
3. **Secrets-availability policy (mandatory environment scoping):** the
   publish credentials — under D6's decided model (user-confirmed), the
   **deployment bearer token (kept)** plus the **repository-scoped CI
   secret(s)** bound per authorised repository (the CI secret **replaces**
   the old per-project publishing secret — **not** a third credential;
   bindings managed by maintainers and staff per D6(c) as amended) — **must
   live in environment-scoped secrets**, with the environment's deployment
   branch/tag protection rules restricting which refs may use the
   environment to exactly the eligible-triggering-ref boundary. This is
   required, not optional: repository secrets are readable by any
   collaborator via an unprotected-branch workflow (see Background), so
   environment scoping is the only mechanism that closes the same-repository
   and `workflow_dispatch`-on-any-ref exposure, beyond the fork-PR semantics
   GitHub already enforces. No other secret may be added to the publishing
   job without re-opening this gate. [08](08-minimal-publish-credential-cutover.md)'s
   cutover already ships the **manual-dispatch** wiring with this scoping;
   this plan **extends the same scoping to the trigger boundary** (the
   environment's deployment protection rules now also gate the automatic
   triggers) — it never re-scopes into repository secrets, and there is no
   legacy-secret scoping state to evidence.

## Scope

1. Trigger wiring per the approach above (`push` targets only; no
   `pull_request` trigger on the publish workflow).
2. The three gate items above as verifiable configuration, each with
   negative tests (below).
3. **The interval timestamp hook (M4):** the five recorded timestamps
   (build-ready event — CI-side; begin accepted; upload complete; finalize
   success; first servable), recorded additively at the points they occur —
   no behavior change; consumed by
   [36](36-build-ready-to-publicly-served-benchmark.md) (hard edge, recorded
   there).
4. Coordination with 05: label resolution runs through 05's **landed**
   mapping — 05 precedes 08 in [08](08-minimal-publish-credential-cutover.md)'s
   prerequisite chain, so it has always landed when this plan does; the
   earlier default-label behavior (tag name, else `latest`) is **historical
   baseline snapshot evidence** only, never a reachable state of this plan
   (and `latest` is a reserved marker under
   [D2](decisions/D2-versioning-schema-and-precedence.md), not a servable
   default).

## Non-goals

- Regex discovery of new branches/tags — [15](15-regex-branch-tag-discovery.md)
  (inherits this gate).
- Custom build commands — [18](18-custom-build-commands.md) (must not weaken
  this gate).
- The credential cutover itself (endpoint enforcement, legacy-secret removal,
  **and the manual-dispatch credential wiring**) —
  [08](08-minimal-publish-credential-cutover.md)'s, landed before this plan;
  this plan adds the automatic triggers and extends the existing scoping; it
  does not re-decide or re-implement the cutover.
- Setting or asserting any latency target — [D5](decisions/D5-rapid-serving-latency-target.md)'s
  as amended and [36](36-build-ready-to-publicly-served-benchmark.md)'s (this
  plan only records the timestamps).
- Re-running the full manual-dispatch validation —
  [34](34-github-actions-publish-validation.md) covers that (a re-run after
  this plan lands is noted there as implementation-gated revalidation —
  standing rule 2).

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 08 — the cutover and environment-scoped wiring its automatic triggers extend.
- Ordering note: prerequisite 08 completes first;
  [15](15-regex-branch-tag-discovery.md), [17](17-multi-project-repository-publishing.md),
  [18](18-custom-build-commands.md), and the publish-dependent validation
  plans land after this plan. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).
- Coordination (soft): [05](05-branch-tag-version-mapping.md) (label
  resolution runs through 05's **already-landed** mapping (no pre-05 state
  exists here — Decision gates, Scope item 3); D6's prevent-and-flag
  conditions — ① repository mismatch, ② source-ref allow-rule violation, ③
  unapproved replacement-source mismatch — are enforced
  **control-plane-side** there and in [08](08-minimal-publish-credential-cutover.md);
  this plan's protected-ref boundary is the GitHub-side complement, and a
  same-source re-publish must pass both layers as an ordinary replacement),
  [18](18-custom-build-commands.md) (untrusted-command interaction noted
  there), [34](34-github-actions-publish-validation.md) (re-validation after
  landing — implementation-gated revalidation), [15](15-regex-branch-tag-discovery.md)
  (inherits this gate), [36](36-build-ready-to-publicly-served-benchmark.md)
  (consumes the interval hook — hard edge recorded there).
  [D5](decisions/D5-rapid-serving-latency-target.md)'s workflow requirement
  (routine valid CI publishes are automatic; named human touchpoints only) is
  satisfied jointly by this plan, [05](05-branch-tag-version-mapping.md),
  and [16](16-superseded-version-auto-disable.md) — this plan's part is the
  trigger and credential machinery, plus the timestamp hook.

## Affected components

`.github/workflows/publish-docs.yaml` (triggers and ref filters — the
cutover pair's wiring landed with [08](08-minimal-publish-credential-cutover.md);
the interval timestamp recording), repository branch/tag protection
rules/rulesets and their CODEOWNERS-style change control, GitHub environment
configuration scoping the publish credentials to the trigger boundary (all
execution-time configuration evidence), `scripts/publish.py` (unchanged by
this plan — its retargeting is 08's cutover),
**`doc_hosting/registry/models.py` (the bounded additive timestamp fields
on the session and publication records) and
`doc_hosting/registry/services.py` (the timestamp recording at the
begin-accepted, upload-complete, finalize-success, and first-servable
transitions)**, `tests/` (the interval-hook unit test).

## Data model change & development-reset expectation

Workflow and repository configuration plus a **bounded additive
schema change**: the interval-hook timestamp fields on the session and
publication records (recorded control-plane timestamps + the carried
run-record reference); fresh state; no backfill. `scripts/publish.py`
remains unchanged.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

See the Authorization & secrets-exposure gate above — it *is* this plan's
security section's operative content. Additionally:

- Fail closed: a trigger event from a ref that cannot be matched to the
  protected-ref boundary publishes nothing and receives no secrets.
- Build inputs (dispatch inputs remain for manual runs) must not be able to
  escape the protected boundary on push runs; manual dispatch from a ref
  outside the boundary receives no environment-scoped credentials.
- No new secrets beyond the cutover pair without re-opening the gate.
- The interval hook records timestamps only — no secrets, no credential
  values, no payload content.

## Rollback

Revert the workflow commit **and the timestamp model/service commits
together** (the additive fields are disposable under the development
reset; no backfill exists to undo); protected-ref and environment
configuration evidence is archived with the plan. No other data
implications; manual dispatch continues working (verified by
[34](34-github-actions-publish-validation.md)'s prior or re-run evidence).
**Rollback must never return publish credentials to repository-secret
scope, and never reintroduce the legacy `project_secret`** — either would
re-open the gate's item-3 exposure or the cutover's rejection; the safe
rollback is reverting the trigger wiring while **keeping** the environment
scoping (or revoking the environment entirely). Standing rule 1 applies:
the environment scoping is the guard; it is retained or the routes it
protects are stopped (triggers disabled) — never silently dropped.

## Testing plan

**Ordering note:** the automatic-trigger positives and negatives run after
[08](08-minimal-publish-credential-cutover.md)'s verified cutover (hard
dependency), on the already environment-scoped manual wiring; the positive
publishes carry the cutover pair. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- **Demonstrated negative test (required):** a `push` from a ref outside the
  protected-ref boundary triggers no publish and its run receives neither
  publish credential — evidenced by run logs showing zero publish steps and
  no secret availability.
- **Demonstrated negative test (required, the hostile-collaborator case):** a
  workflow file added on an **unprotected branch** (same repository) runs
  and **cannot read any publish credential** — the deployment bearer token
  **or** any binding's repo-scoped CI secret — evidenced by that run's logs
  showing the environment-scoped secrets as unavailable. This is the oracle
  that fails under repository-level secrets and passes only under the
  mandatory gate item 3. **Both** credentials are asserted inaccessible.
- **Demonstrated negative test (required):** a workflow edit pushed from an
  unprotected ref cannot affect the protected-trigger or protection
  configuration (protection-rule evidence: the edit lands only as a PR the
  protection rules gate).
- **Demonstrated negative test (required):** manual `workflow_dispatch` from
  a ref outside the boundary reaches no publish credential.
- Positive: a protected branch merge and a protected tag push each publish
  end-to-end under the cutover pair (recorded; full end-to-end evidence may
  defer to 34's re-run as implementation-gated revalidation — standing rule
  2).
- **Interval hook (required, additive):** a triggered publish records all
  five timestamps (build-ready event — CI-side —, begin accepted, upload
  complete, finalize success, first servable); **build-ready is recorded
  before and independently of begin-accepted** (never equated), and the
  recorded hook data is consumed by [36](36-build-ready-to-publicly-served-benchmark.md)'s
  measurement.
- Unit suite remains green (`uv run pytest tests/unit`) — **the only
  server-side change is the additive timestamp recording**
  (`doc_hosting/registry/models.py` + `services.py`, asserted by the
  interval-hook unit test above); no other server-side behavior changed.

## Acceptance criteria

- [ ] A protected-ref ruleset boundary (pattern-capable, review-recorded)
      exists; only refs inside it publish automatically.
- [ ] Push/dispatch from a ref outside the boundary publishes **nothing** and
      receives **no credentials** (demonstrated negative test).
- [ ] A workflow file added on an unprotected branch **cannot read either
      publish credential** — the deployment bearer token or any binding's
      repo-scoped CI secret (demonstrated negative test — the
      hostile-collaborator oracle).
- [ ] The cutover credential pair is environment-scoped with deployment
      branch/tag protection rules matching the boundary; neither credential
      is a repository secret (configuration evidence attached); the legacy
      `project_secret` is absent from the workflow entirely.
- [ ] No `pull_request` trigger exists on the publish workflow; PR runs never
      reach the publish job.
- [ ] Workflow/build-input changes from unprotected refs cannot affect
      protected triggers or the protection configuration
      (protection/CODEOWNERS evidence attached).
- [ ] **The interval hook records the five M4 timestamps on every triggered
      publish** — build-ready never equated with begin-accepted —
      consumable by [36](36-build-ready-to-publicly-served-benchmark.md).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The protected-ref ruleset definition; the environment-scoping configuration
evidence (the cutover pair is environment-scoped, never repository secrets);
branch/tag protection + CODEOWNERS evidence; the four negative and the
positive run logs (workflow run URLs); a sample of the recorded interval-hook
timestamps; the label-resolution coordination note with 05.
