# Plan 34 — GitHub Actions publish validation (and Canonical Sphinx Stack acceptance)

## Status

Proposed — not implemented.

**Plan type:** Validation. **Lineage:** formerly plan 22 (renumbered and
amended in the updated-requirements replan; gains the Canonical Sphinx
Stack compatibility acceptance — A15).

## Traceability

**Requirements (updated):** CORE-FUNC-2 (the stack-compatibility
acceptance: a stack-built documentation set serves with theme assets and
client-side components intact), CORE-SEC-1 (the credential-path exercise);
supports CORE-FUNC-3.

**Register:** A15. **Legacy IDs:** VG-3 — historical cross-reference only
(the old assessment basis is a deleted working-tree file; state at git
`133a78f`).

## Background & evidence

- VG-3: the old assessment's Limitations note "No external deployment or
  GitHub Actions run was tested" — the assessment did not validate the
  supplied publish workflow end-to-end. Verified current shape:
  [`.github/workflows/publish-docs.yaml`](../.github/workflows/publish-docs.yaml)
  is `workflow_dispatch`-only (`:3–14`) and builds dirhtml (`:33–56`),
  publishing via repository variables/secrets (`DOC_HOSTING_API_URL`,
  `DOC_HOSTING_API_TOKEN`, `DOC_HOSTING_PROJECT_SECRET`,
  `DOC_HOSTING_DOMAIN`) — the legacy credential wiring that
  [08](08-minimal-publish-credential-cutover.md)'s cutover replaces.
- **This repository's own docs are a Canonical Sphinx Stack build**
  (Observed: [`docs/requirements.txt`](../docs/requirements.txt) pins
  `canonical-sphinx~=0.6` plus the canonical extension set;
  `pyproject.toml`'s docs group) — the stack-acceptance exercise publishes
  exactly this build and asserts it serves intact.
- CORE-FUNC-2 (verbatim, `updated-requirements.md:21`): "The system supports
  serving content produced by the Canonical Sphinx Stack" — the
  requirement-level acceptance is this plan's stack exercise, asserting the
  served set **alongside [11](11-reader-version-switcher.md)/[12](12-non-default-version-banner.md)'s
  landed injected components** (hard dependencies).

## Decision gates

None.

## Goal & bounded outcome

One recorded end-to-end manual-dispatch run of the publish workflow against a
disposable deployment: build → publish → serve verification, closing VG-3
with evidence; **plus the Canonical Sphinx Stack compatibility acceptance
(A15)**: a stack-built documentation set (this repo's docs) serves with
theme assets and client-side components intact **alongside
[11](11-reader-version-switcher.md)/[12](12-non-default-version-banner.md)'s
landed injected components**. Bounded: exercise and record; no workflow
change is in scope.

## Scope

1. Prerequisites: a reachable doc-hosting deployment (e.g., the local Juju
   environment from [33](33-juju-integration-validation.md), if available —
   optional reuse) exposed to a GitHub runner, or a self-hosted runner per
   the existing how-to's guidance
   ([`docs/how-to/publish-documentation.rst`](../docs/how-to/publish-documentation.rst)
   — "A GitHub-hosted runner cannot reach a private MicroK8s cluster; expose
   the service securely or use a self-hosted runner").
2. Dispatch the workflow once on a test root; capture the run log (publish
   steps) — secrets masked. **State-aware dispatch (the credential
   exercise is unchanged):** the dispatch carries an **explicit, safe,
   non-reserved `version` input** — never the reserved
   `default`/`stable`/`latest` markers (per
   [D2](decisions/D2-versioning-schema-and-precedence.md) and the dispatch
   rule recorded below) — recording the source/canonical-alias rules that
   applied. **Pre-[08](08-minimal-publish-credential-cutover.md)** the root
   is still claimable by the publish's own first claim under the
   legacy/current claim rules ([06](06-project-registration-and-approval-flow.md)'s
   approval machinery exists but is inert; CI-created roots are still
   possible) and the legacy credential pair applies; **post-08** the root is
   **pre-approved** (a staff approval per
   [06](06-project-registration-and-approval-flow.md)/[D1](decisions/D1-approved-paths.md)
   — CI never creates roots) and the cutover pair applies. The
   `--version`/dispatch input is **label selection only — it never bypasses
   or rewrites the recorded provenance** (the attested binding + ref claims
   stand, per [05](05-branch-tag-version-mapping.md)).
3. Verify serving: the published root serves the built documentation, and the
   versions API lists the published version — **per the applicable state's
   rule** (with [01](01-serving-publication-gating-and-version-enablement.md)
   landed: after an explicit authorized enablement; against the pre-01
   baseline: immediately — the pre-01 baseline variant below is only
   executable if that baseline actually exists at execution).
4. **The stack-compatibility acceptance (A15 — this plan's own
   requirement-level assertion):** the served stack-built set (this repo's
   docs) serves with **theme assets and client-side components intact**
   (recorded fetches of assets/components, verified against the stack
   build's own outputs) **alongside
   [11](11-reader-version-switcher.md)/[12](12-non-default-version-banner.md)'s
   landed injected components** (the switcher/banner render correctly on the
   served stack pages; no asset clobbering, no double injection).
5. Record results; failures become documented findings with proposed
   follow-ups (no in-flight fixes).

**Evidence forms (distinct, never conflated):**

1. **Initial-baseline variant (standing rule 2's initial validation) —
   only if the actual pre-01 baseline exists at execution:** the baseline
   behavior this variant claims — claim via first publish, the legacy
   credential pair, **immediate serving** — is present **only** before
   [01](01-serving-publication-gating-and-version-enablement.md) lands
   (01 starts new versions disabled) and before
   [08](08-minimal-publish-credential-cutover.md) (08 rejects the legacy
   pair). If that baseline no longer exists at execution time, the
   initial-baseline evidence is **explicitly unavailable — recorded as
   unavailable with the reason** (never fabricated, never substituted, and
   no later-state run is relabeled as it). The legacy-baseline behavior
   then being **unexercised is reported as a gap** in the evidence record
   — it is **not a gate** on anything; the two are independent.
2. **State-aware integration exercise (executable in every permissible
   placement — this plan's acceptance):** dispatch the workflow against the
   actual deployment and assert the **actual active policy**: with
   [01](01-serving-publication-gating-and-version-enablement.md) landed,
   the publish is followed by an **explicit authorized enablement** (D2
   rule 1) before the serving and versions-API checks; after
   [08](08-minimal-publish-credential-cutover.md), the credential pair is
   the deployment bearer token plus the binding's repo-scoped CI secret
   with the [06](06-project-registration-and-approval-flow.md)
   pre-approval; before 08, the legacy pair with first-claim roots. The run
   records **which state applied and the exact commit**.
3. **Implementation-gated revalidation (standing rule 2 — a separate
   recorded exercise, owned at this plan's landing, never a silent
   amendment of either form above):** after
   [14](14-publish-triggers-on-merge-and-tag.md) and
   [08](08-minimal-publish-credential-cutover.md) land, re-run the exercise
   under [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)'s
   user-confirmed credential model with the
   [06](06-project-registration-and-approval-flow.md) pre-approval and the
   D2-rule-1 explicit enablement before the serving and versions-API checks.

Stage-fixture or dry-run checks (stubbed publish step) are **non-gating**
in any state and never certify any of the three forms.

## Non-goals

- Adding automatic triggers — [14](14-publish-triggers-on-merge-and-tag.md).
- Multi-project, PDF, or custom-build variants —
  [17](17-multi-project-repository-publishing.md), [13](13-pdf-publishing-serving-and-reader-affordance.md),
  [18](18-custom-build-commands.md) (and PDF's end-to-end run is
  [35](35-pdf-publish-validation.md)).
- Changing the workflow file.
- Asserting anything about the stack beyond what the exercise demonstrates
  (theme assets and client-side components verified on the served set —
  A15's bounded acceptance).

## Proposed approach

Straight execution and evidence capture; the reusable-deployment note
([33](33-juju-integration-validation.md)) keeps the cost bounded. The
stack-acceptance fetches are compared against the stack build's own outputs
(source-of-truth comparison per documentation standards).

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 11, 12 — the landed injected components its stack acceptance asserts alongside.
- Ordering note: prerequisites 11/12 complete first; the exercise is
  state-aware for the credential model (legacy pair pre-08, cutover pair
  post-08 — recorded either way). No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).
- Coordination (soft): [33](33-juju-integration-validation.md) (optional
  shared deployment); [14](14-publish-triggers-on-merge-and-tag.md)
  (post-landing re-run follow-up, recorded as implementation-gated
  revalidation — standing rule 2).

## Affected components

None (validation task). The workflow file is exercised, not modified.

## Data model change & development-reset expectation

N/A — no schema change. The published content targets disposable development
storage (greenfield baseline); removing it afterward is a manual, documented
cleanup step.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The run uses the repository/deployment variables and secrets exactly as
  the workflow defines; evidence excerpts are masked (no credential values
  in the record).
- Expose the disposable deployment securely per the how-to's TLS guidance;
  the deployment is torn down after the exercise.

## Rollback

Tear down the disposable deployment and delete the test root's development
content (manual, documented). No repository changes to revert.

## Testing plan

**Ordering note (state-aware):** the exercise is executable in either
credential state (pre-[08](08-minimal-publish-credential-cutover.md) the
legacy pair, post-08 the cutover pair) and asserts the actual active
policy; the initial-baseline variant runs **only** against an actual
pre-01 baseline, else it is recorded as explicitly unavailable; the owned
revalidation runs **after 14/08 land**; **no baseline pass is ever
fabricated or substituted**. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- A complete manual-dispatch run of `publish-docs.yaml` succeeded as the
  **state-aware integration exercise**, asserting the **actual active
  policy** (01 landed: explicit authorized enablement before serving checks;
  post-08: the cutover pair with the [06](06-project-registration-and-approval-flow.md)
  pre-approval; pre-08: the legacy pair with first-claim roots) — with the
  run URL, the masked logs, **the applicable state, and the exact commit**
  recorded.
- The published documentation serves from the deployment and the versions
  API lists it, per the applicable state's rule.
- **The stack-compatibility acceptance (A15):** the served stack-built set
  (this repo's docs) serves with **theme assets and client-side components
  intact** — recorded fetches compared against the stack build's own
  outputs — **alongside [11](11-reader-version-switcher.md)/[12](12-non-default-version-banner.md)'s
  landed injected components** (the switcher and banner render correctly on
  the served stack pages; no asset clobbering, no double injection).
- No repository file changed.

## Acceptance criteria

- [ ] A complete manual-dispatch run of `publish-docs.yaml` succeeded as the
      **state-aware integration exercise**, asserting the **actual active
      policy** — with the run URL, the masked logs, the applicable state,
      and the exact commit recorded.
- [ ] The published documentation serves from the deployment and the
      versions API lists it, per the applicable state's rule.
- [ ] **The Canonical Sphinx Stack compatibility acceptance (A15,
      CORE-FUNC-2):** the stack-built documentation set serves with theme
      assets and client-side components intact **alongside
      [11](11-reader-version-switcher.md)/[12](12-non-default-version-banner.md)'s
      landed injected components** — recorded evidence, never an incidental
      publish.
- [ ] No repository file changed.
- [ ] The initial-baseline variant is either executed against an actual
      pre-01 baseline **or recorded as explicitly unavailable** with the
      reason (the legacy-baseline behavior then unexercised is reported as
      a gap — not a gate on anything); no run from a later state is ever
      relabeled as baseline evidence.
- [ ] The implementation-gated re-run (once
      [14](14-publish-triggers-on-merge-and-tag.md)/[08](08-minimal-publish-credential-cutover.md)
      land, under the cutover credential model with the
      [06](06-project-registration-and-approval-flow.md) pre-approval and
      D2-rule-1 enablement prerequisites) is recorded as a separate
      follow-up exercise — never folded silently into either evidence form
      above.

## Validation evidence to attach on execution

Workflow run URL; serving verification (fetched page + versions API
response); the stack-compatibility fetch evidence (assets/components
compared against the stack build's outputs, alongside the landed switcher
and banner); cleanup note; and, when executed, the re-run's own URL and
recorded state.
