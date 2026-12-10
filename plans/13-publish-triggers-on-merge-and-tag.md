# Plan 13 — Publish triggers on merge and tag

## Status

Proposed — not implemented.

## Traceability

PB-1, RC-5 (part).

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
  deployment-wide bearer token — the credential that can claim any unclaimed
  root. This plan's gate exists to close exactly that exposure; it is a
  **requirement to be satisfied and evidenced at execution**, not a claim
  that any configuration exists today.

## Decision gates

None. (Branch/tag → version *labels* come from
[12](12-branch-tag-version-mapping.md), which has **always already landed**
when this plan executes: this plan hard-depends on
[05](05-project-modification-authorization.md), whose group-prerequisite
chain (`01 → 02 → 08 → 12`) puts 12 before the group — **there is no pre-12
mode**. The current default-label behavior — tag name or `latest`, with the
`--version` input override — is **historical snapshot evidence of the
pre-alignment baseline only**, never a reachable state of this plan, and the
reserved `latest` marker is not a servable label choice once
[08](08-versioning-schema-and-ordering.md) has landed.)
[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)
(DECIDED — not implemented) fixes the publish-auth model this plan wires
credentials for: **CI-only publishing** (GitHub Actions initially; no direct
human publishes — a `workflow_dispatch` run is still a CI run), authenticated
with the **deployment bearer token (kept)** plus a **repository-scoped CI
secret** — which **replaces** the old per-project publishing secret
(`project_secret`); it is **not** a third credential (D6, user-confirmed) —
plus **self-reported attestation** recorded as **claims, not cryptographic
proof**.

## Goal & bounded outcome

Pushes/merges to a configured branch and pushes of configured tags
automatically build and publish documentation through the supplied workflow —
restricted to a **protected-ref boundary enforced by repository protection
rules/rulesets** (which can match patterns, so newly created refs can be
inside it), with mandatory environment-scoped secrets, workflow-input change
control, and a secrets-availability policy, proven by negative tests. Bounded:
trigger wiring + trust-boundary gate; discovery of *new* refs is
[14](14-regex-branch-tag-discovery.md)'s. **This plan lands after
[05](05-project-modification-authorization.md)'s credential cutover (hard
dependency): safe future automation exists only after the authorization and
credential enforcement it wires for. The cutover pair (bearer + binding CI
secret) is already environment-scoped by 05's minimal manual-dispatch
wiring — this plan adds the automatic triggers and extends that existing
scoping to the trigger boundary below; it never re-scopes into repository
secrets, and its negative tests assert against the final pair.**

## Proposed approach

Extend `publish-docs.yaml`'s `on:` block with `push` targets for branches and
tags inside the protected-ref boundary (exact YAML shape is an engineering
option; workflow `branches`/`tags` filters may act as a fast path, but the
authoritative boundary is the protection configuration in the gate below).
**No `pull_request` trigger is added to the publish workflow:** PR runs never
reach the publish job (pull-request validation stays in the test workflow).
Label resolution runs through [12](12-branch-tag-version-mapping.md)'s
**landed** mapping (12 precedes the group via
[05](05-project-modification-authorization.md)'s prerequisite chain; no
pre-12 default-label state exists here). Publish steps stay as they are
(dirhtml build → manifest upload → finalize), except that the credentials are
the cutover pair, environment-scoped per the gate below.

## Authorization & secrets-exposure gate (required format for this plan)

1. **Eligible-triggering-ref boundary (protected-ref rules, not a name
   enumeration):** publishing may be triggered only by refs inside a
   repository protection-rule/ruleset boundary — rules that can match
   **patterns** (protected branch patterns, protected tag patterns), so that
   [14](14-regex-branch-tag-discovery.md)'s regex can select **newly created**
   refs inside the boundary without changing an enumeration. The concrete
   ruleset definition (which patterns, which rules) is review-recorded and
   attached as configuration evidence at execution; nothing outside the
   boundary publishes — including look-alike refs and manually named refs.
   **This item extends — never first-establishes — the credential secret
   boundary:** [05](05-project-modification-authorization.md)'s landing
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
   bindings managed by maintainers and staff per D6(c)) — **must live in
   environment-scoped secrets**, with the environment's deployment
   branch/tag protection rules restricting which refs may use the
   environment to exactly the eligible-triggering-ref boundary. This is
   required, not optional: repository secrets are readable by any
   collaborator via an unprotected-branch workflow (see Background), so
   environment scoping is the only mechanism that closes the same-repository
   and `workflow_dispatch`-on-any-ref exposure, beyond the fork-PR semantics
   GitHub already enforces. No other secret may be added to the publishing
   job without re-opening this gate. [05](05-project-modification-authorization.md)'s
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
3. Coordination with 12: label resolution runs through 12's **landed**
   mapping — 12 precedes the `{04, 05}` group in
   [05](05-project-modification-authorization.md)'s prerequisite chain, so it
   has always landed when this plan does; the earlier default-label behavior
   (tag name, else `latest`) is **historical baseline snapshot evidence**
   only, never a reachable state of this plan (and `latest` is a reserved
   marker under [D2](decisions/D2-versioning-schema-and-precedence.md), not
   a servable default).

## Non-goals

- Regex discovery of new branches/tags — [14](14-regex-branch-tag-discovery.md)
  (inherits this gate).
- Custom build commands — [17](17-custom-build-commands.md) (must not weaken
  this gate).
- The credential cutover itself (endpoint enforcement, legacy-secret removal,
  **and the manual-dispatch credential wiring**) —
  [05](05-project-modification-authorization.md)'s, landed before this plan;
  this plan adds the automatic triggers and extends the existing scoping; it
  does not re-decide or re-implement the cutover.
- Re-running the full manual-dispatch validation —
  [22](22-github-actions-publish-validation.md) covers that (a re-run after
  this plan lands is noted there as implementation-gated revalidation —
  standing rule 2).

## Dependencies & coordination

- Hard dependencies: [05](05-project-modification-authorization.md) — the
  credential cutover and authorization enforcement this plan builds on
  (05 ships the environment-scoped manual-dispatch wiring; this plan adds
  automatic triggers and the full protected-ref gate on top); automation is
  only safe after it lands.
- Coordination (soft): [12](12-branch-tag-version-mapping.md) (label
  resolution runs through 12's **already-landed** mapping (no pre-12 state
  exists here — Decision gates, Scope item 3); D6's prevent-and-flag
  conditions —
  ① repository mismatch, ② source-ref allow-rule violation, ③ unapproved
  replacement-source mismatch — are enforced **control-plane-side** there and
  in [05](05-project-modification-authorization.md); this plan's
  protected-ref boundary is the GitHub-side complement, and a same-source
  re-publish must pass both layers as an ordinary replacement),
  [17](17-custom-build-commands.md) (untrusted-command interaction noted
  there), [22](22-github-actions-publish-validation.md) (re-validation after
  landing — implementation-gated revalidation), [14](14-regex-branch-tag-discovery.md)
  (inherits this gate). [D5](decisions/D5-rapid-serving-latency-target.md)'s
  workflow requirement (routine valid CI publishes are automatic; named
  human touchpoints only) is satisfied jointly by this plan,
  [12](12-branch-tag-version-mapping.md), and
  [15](15-superseded-version-auto-disable.md) — this plan's part is the
  trigger and credential machinery.

## Affected components

`.github/workflows/publish-docs.yaml` (triggers and ref filters — the
cutover pair's wiring landed with
[05](05-project-modification-authorization.md)), repository branch/tag
protection rules/rulesets and their CODEOWNERS-style change control, GitHub
environment configuration scoping the publish credentials to the trigger
boundary (all execution-time configuration evidence),
`scripts/publish.py` (unchanged by this plan — its retargeting is 05's
cutover), `tests/` (no unit surface; validation is workflow-level evidence).

## Data model change & development-reset expectation

N/A — workflow and repository configuration only; no schema, no stored data.

## Security considerations

See the Authorization & secrets-exposure gate above — it *is* this plan's
security section's operative content. Additionally:

- Fail closed: a trigger event from a ref that cannot be matched to the
  protected-ref boundary publishes nothing and receives no secrets.
- Build inputs (dispatch inputs remain for manual runs) must not be able to
  escape the protected boundary on push runs; manual dispatch from a ref
  outside the boundary receives no environment-scoped credentials.
- No new secrets beyond the cutover pair without re-opening the gate.

## Rollback

Revert the workflow commit; protected-ref and environment configuration
evidence is archived with the plan. No data implications; manual dispatch
continues working (verified by
[22](22-github-actions-publish-validation.md)'s prior or re-run evidence).
**Rollback must never return publish credentials to repository-secret
scope, and never reintroduce the legacy `project_secret`** — either would
re-open the gate's item-3 exposure or the cutover's rejection; the safe
rollback is reverting the trigger wiring while **keeping** the environment
scoping (or revoking the environment entirely). Standing rule 1 applies:
the environment scoping is the guard; it is retained or the routes it
protects are stopped (triggers disabled) — never silently dropped.

## Testing plan

**Rollout execution: after-group** (semantically ordered after
[05](05-project-modification-authorization.md) — hard dependency). The
automatic-trigger positives and
negatives run after 05's verified cutover, on the already
environment-scoped manual wiring; the
positive publishes carry the cutover pair. Owner of post-group
revalidation: [22](22-github-actions-publish-validation.md)'s owned re-run
covers the manual-dispatch exercise; this plan's own negatives certify at
its landing.

- **Demonstrated negative test (required):** a `push` from a ref outside the
  protected-ref boundary triggers no publish and its run receives neither
  publish credential — evidenced by run logs showing zero publish steps and
  no secret availability.
- **Demonstrated negative test (required, the hostile-collaborator case):**
  a workflow file added on an **unprotected branch** (same repository) runs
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
  defer to 22's re-run as implementation-gated revalidation — standing rule
  2).
- Unit suite remains green (`uv run pytest tests/unit`) — nothing server-side
  changed.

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
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The protected-ref ruleset definition; the environment-scoping configuration
evidence (the cutover pair is environment-scoped, never repository secrets);
branch/tag protection + CODEOWNERS evidence; the four negative and the
positive run logs (workflow run URLs); the label-resolution coordination
note with 12.
