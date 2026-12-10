# Plan 22 — GitHub Actions publish validation (VG-3)

## Status

Proposed — not implemented.

## Traceability

VG-3.

## Background & evidence

- VG-3: the assessment's Limitations note "No external deployment or GitHub
  Actions run was tested" — the assessment did not validate the supplied
  publish workflow end-to-end. Verified current shape:
  [`.github/workflows/publish-docs.yaml`](../.github/workflows/publish-docs.yaml)
  is `workflow_dispatch`-only (`:3–14`) and builds dirhtml (`:33–56`),
  publishing via repository variables/secrets (`DOC_HOSTING_API_URL`,
  `DOC_HOSTING_API_TOKEN`, `DOC_HOSTING_PROJECT_SECRET`,
  `DOC_HOSTING_DOMAIN`).

## Decision gates

None.

## Goal & bounded outcome

One recorded end-to-end manual-dispatch run of the publish workflow against a
disposable deployment: build → publish → serve verification, closing VG-3
with evidence. Bounded: exercise and record; no workflow change is in scope.
The evidence is **state-labelled**: the *initial-baseline* variant below is
executable only against the actual pre-01 baseline; in every other
placement VG-3 closes via the **state-aware integration exercise** that
asserts the **actual active policy**. The implementation-gated
revalidation below is a separate recorded exercise — never substituted for
either, and no post-cutover run is ever relabeled baseline evidence.

## Scope

1. Prerequisites: a reachable doc-hosting deployment (e.g., the local Juju
   environment from [21](21-juju-integration-validation.md), if available —
   optional reuse) exposed to a GitHub runner, or a self-hosted runner per
   the existing how-to's guidance
   ([`docs/how-to/publish-documentation.rst`](../docs/how-to/publish-documentation.rst)
   — "A GitHub-hosted runner cannot reach a private MicroK8s cluster; expose
   the service securely or use a self-hosted runner").
2. Dispatch the workflow once on a test root; capture the run log (publish
   steps) — secrets masked. **State-aware dispatch:** the initial-baseline
   variant (only against the actual pre-01 baseline) uses today's default
   inputs (omitted version → `latest`,
   [`scripts/publish.py:64–68`](../scripts/publish.py)) on a root claimed by
   first publish — recorded as baseline behavior only. **Before the group**
   (a permissible placement after
   [01](01-serving-publication-gating-and-version-enablement.md) has
   landed, before the `{04, 05}` release) the root is still **claimed by
   the publish's own first claim under the legacy/current claim rules** —
   **no dashboard exists there yet**
   ([04](04-claim-authorization-and-approved-paths.md) delivers the
   dashboard claim surface) and CI still creates roots — with the
   **explicit authorized enablement** before the serving checks; **in
   every post-group state** the root is **dashboard-pre-claimed** (a
   privileged account per
   [04](04-claim-authorization-and-approved-paths.md)/D1 — CI never creates
   roots). In both non-baseline states the dispatch carries an
   **explicit, safe, non-reserved `version` input** — a custom label
   consistent with the
   project's recorded source claim, supplied through the `version` dispatch
   input the existing how-to documents
   ([`docs/how-to/publish-documentation.rst:34–35`](../docs/how-to/publish-documentation.rst))
   with a safe value instead of the reserved omitted default (**no specific
   literal is invented or enforced here**) — recording the
   source/canonical-alias rules that applied (the recorded source ref and
   its effective name per [08](08-versioning-schema-and-ordering.md)'s alias
   rule). The `--version`/dispatch input is **label selection only — it
   never bypasses or rewrites the recorded provenance** (the attested binding
   + ref claims stand, per [12](12-branch-tag-version-mapping.md)). **No
   reserved fallback:** the reserved `default`/`stable`/`latest` markers are
   never used — until [12](12-branch-tag-version-mapping.md) replaces the
   hard-coded default, the explicit safe input is the exercise's only
   reliable route (`latest` is reserved under
   [D2](decisions/D2-versioning-schema-and-precedence.md) and cannot be
   enabled without a safe alias once 08 has landed); once 12 has landed,
   the version is selected from the actual source classification.
3. Verify serving: the published root serves the built documentation, and the
   versions API lists the published version — **per the applicable state's
   rule** (with [01](01-serving-publication-gating-and-version-enablement.md)
   landed: after an explicit authorized enablement; pre-01 baseline:
   immediately).
4. Record results; failures become documented findings with proposed
   follow-ups (no in-flight fixes).

**Rollout execution: before-group or after-group** (per the
[README](README.md) rollout contract)**:** no
dispatch exercise is valid inside the deployment window (all publishing
is held fail-closed there) — this
plan never asserts a run in the window. The three evidence forms are
distinct and never conflated:

1. **Initial-baseline variant (standing rule 2's initial validation) —
   only if the actual pre-01 baseline exists at execution:** the baseline
   behavior this variant claims — claim via first publish, the legacy
   credential pair, **immediate serving** — is present **only** before
   [01](01-serving-publication-gating-and-version-enablement.md) lands
   (01 starts new versions disabled) and before the group (05 rejects the
   legacy pair). If that baseline no longer exists at execution time, the
   initial-baseline evidence is **explicitly unavailable — recorded as
   unavailable with the reason** (never fabricated, never substituted, and
   no later-state run is relabeled as it). The legacy-baseline behavior
   then being **unexercised is reported as a gap** in the evidence record
   — it is **not a gate** on the authorization deployment; the two are
   independent.
2. **State-aware integration exercise (executable in every permissible
   placement — this plan's acceptance):** dispatch the workflow against the
   actual deployment and assert the **actual active policy**: with
   [01](01-serving-publication-gating-and-version-enablement.md) landed,
   the publish is followed by an **explicit authorized enablement** (D2
   rule 1) before the serving and versions-API checks; after
   [05](05-project-modification-authorization.md), the credential pair is
   the deployment bearer token plus the binding's repo-scoped CI secret
   with the D1 pre-claim; before either, the legacy pair with immediate
   serving. The run records **which state applied and the exact commit**.
3. **Implementation-gated revalidation (standing rule 2 — a separate
   recorded exercise, owned at this plan's landing, never a silent
   amendment of either form above):** after
   [13](13-publish-triggers-on-merge-and-tag.md) and
   [05](05-project-modification-authorization.md) land, re-run the exercise
   under [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)'s
   user-confirmed credential model with the D1 dashboard pre-claim
   ([04](04-claim-authorization-and-approved-paths.md)) and the D2-rule-1
   explicit enablement before the serving and versions-API checks.

Stage-fixture or dry-run checks (stubbed publish step) are **non-gating**
in any state and never certify any of the three forms.

## Non-goals

- Adding automatic triggers — [13](13-publish-triggers-on-merge-and-tag.md).
- Multi-project, PDF, or custom-build variants —
  [16](16-multi-project-repository-publishing.md), [11](11-pdf-publishing-and-serving.md),
  [17](17-custom-build-commands.md) (and PDF's end-to-end run is
  [23](23-pdf-publish-validation.md)).
- Changing the workflow file.

## Proposed approach

Straight execution and evidence capture; the reusable-deployment note (21)
keeps the cost bounded.

## Dependencies & coordination

- Hard dependencies: none (the state-aware integration exercise asserts
  whatever policy is actually active at execution; the re-run is gated on
  05/13 landing — recorded, never precondition-blocking this plan's
  initial exercise).
- Coordination (soft): [21](21-juju-integration-validation.md) (optional
  shared deployment); [13](13-publish-triggers-on-merge-and-tag.md)
  (post-landing re-run follow-up, recorded as implementation-gated
  revalidation — standing rule 2).

## Affected components

None (validation task). The workflow file is exercised, not modified.

## Data model change & development-reset expectation

N/A — no schema change. The published content targets disposable development
storage (greenfield baseline); removing it afterward is a manual, documented
cleanup step.

## Security considerations

- The run uses repository variables/secrets exactly as the workflow defines;
  evidence excerpts are masked (no credential values in the record).
- Expose the disposable deployment securely per the how-to's TLS guidance;
  the deployment is torn down after the exercise.

## Rollback

Tear down the disposable deployment and delete the test root's development
content (manual, documented). No repository changes to revert.

## Testing plan

The dispatch exercise *is* the test; its recorded outcome (steps succeeded,
serving verified) is the deliverable. **Rollout execution: before-group or
after-group** — the
state-aware integration exercise is executable in either placement and
asserts the actual active policy ([01](01-serving-publication-gating-and-version-enablement.md)
enablement / [05](05-project-modification-authorization.md) pair as
applicable); the initial-baseline variant runs **only** against an actual
pre-01 baseline, else it is recorded as explicitly unavailable; the owned
revalidation runs **after the group**; no valid exercise exists inside the
deployment window; **no baseline pass is ever fabricated or substituted**.

## Acceptance criteria

- [ ] A complete manual-dispatch run of `publish-docs.yaml` succeeded as the
      **state-aware integration exercise**, asserting the **actual active
      policy** (01 landed: explicit authorized enablement before serving
      checks; post-05: the cutover pair with the D1 pre-claim; pre-01
      baseline only if actually deployed: legacy pair, immediate serving) —
      with the run URL, the masked logs, **the applicable state, and the
      exact commit** recorded.
- [ ] The published documentation serves from the deployment and the
      versions API lists it, per the applicable state's rule.
- [ ] No repository file changed.
- [ ] The initial-baseline variant is either executed against the actual
      pre-01 baseline **or recorded as explicitly unavailable** with the
      reason (the legacy-baseline behavior then unexercised is reported as
      a gap — not a gate on the authorization deployment); no run from a
      later state is ever relabeled as baseline evidence.
- [ ] The implementation-gated re-run (**after the group**, once 05/13 land,
      under the cutover credential model with the D1 pre-claim and D2-rule-1
      enablement prerequisites) is recorded as a separate follow-up exercise
      — never folded silently into either evidence form above.

## Validation evidence to attach on execution

Workflow run URL; serving verification (fetched page + versions API response);
cleanup note; and, when executed, the re-run's own URL and recorded state.
