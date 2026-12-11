# Plan 42 — PR preview publishing and serving

## Status

Proposed — not implemented. Aligned with
[D7](decisions/D7-reader-identity-and-read-access-policy.md) (proposed per
the updated-requirements precedence — revision pending owner approval).

**Plan type:** Engineering (Long term). **Lineage:** new plan created in
the updated-requirements replan (LT-2 had no plan; the pinned handoff
contract below is its controlling security artifact).

## Traceability

**Requirements (updated):** LT-2 ("Maintainers can enable PR previews for
merge requests when replacing RTD (note: this can go into the Sphinx Stack
— but is still required)").

**Register:** A8 (the LT cluster's preview half). **Legacy IDs:** none (the
old basis — a deleted working-tree file, state at git `133a78f` — had no
preview plan; the old plan 13's explicit no-PR-trigger non-goal is
superseded here for the *preview* class — the publish workflow itself still
carries no `pull_request` trigger).

## Background & evidence

- LT-2 (verbatim, `updated-requirements.md:116`): "Maintainers can enable PR
  previews for merge requests when replacing RTD (note: this can go into
  the Sphinx Stack — but is still required)" — the requirement pre-authorizes
  a stack-side home for the build workflow's generalization; the serving-side
  preview class and the secure build→publish trust boundary are
  doc-hosting's, and this plan dogfoods them on this repository so nothing
  depends on unplanned external work.
- The publish workflow carries **no** `pull_request` trigger
  ([14](14-publish-triggers-on-merge-and-tag.md)'s preserved non-goal) —
  the preview path below is a **separate untrusted-build workflow**, never
  the publish workflow.

## Decision gates

[D7](decisions/D7-reader-identity-and-read-access-policy.md) — proposed
(e) records LT-2's interface: doc-hosting hosts previews per this plan's
secure acceptance contract; stack-side build-workflow generalization is
external. **Design gate G7 (open) — the preview fork policy:** fork PRs
require the environment's required-reviewer approval before the trusted job
runs (recorded before execution; the fork-approval negative below reads
the gate's value). Soft: [41](41-read-access-gating-login-required-projects.md)'s
reader gate (gated previews interplay — recorded either way).

## Goal & bounded outcome

Maintainers can enable PR previews, with **one pinned secure build→publish
trust boundary** and a serving-side preview class — **dogfooded on this
repository so nothing depends on unplanned external work**.

**The pinned handoff contract (no alternatives left open):**

- **Untrusted build workflow** (`on: pull_request`, holds **no credentials** —
  fork PRs included; GitHub's outside-collaborator approval still applies):
  builds the docs and uploads the build as a workflow artifact named by its
  run ID.
- **Trusted publish workflow** (`on: workflow_run`, triggered **only** by
  that named preview-build workflow's completion): runs in the
  **default-branch context with the environment-scoped pair**, and verifies,
  before any publish:
  1. **source workflow identity** — the triggering run is the preview-build
     workflow (matched by workflow name/path as defined on the default
     branch), not any other;
  2. **repository policy** — `workflow_run.head_repository.full_name`:
     same-repository head → proceed; **fork head → the job runs only
     inside an environment with a required-reviewer approval (gate G7)**
     recorded by a maintainer;
  3. **event and PR relation** — `workflow_run.event == pull_request`; the
     PR number and head SHA are taken from the run context **and
     re-verified via the GitHub API** (a spoofed `pull_requests` metadata
     blob fails the re-check);
  4. **artifact binding** — the artifact is fetched **by run ID via the API**
     (exactly the artifact produced by that run); a user- or
     artifact-supplied pointer to any other artifact is rejected;
  5. **destination and credentials** — the target project and preview label
     derive from repository configuration/run context only; **artifact
     content can never steer destination or credentials**; the pair comes
     only from the protected environment.
- The trusted job **never checks out PR code**; it uploads the artifact's
  files as-is.

**Serving side:** a **preview publication class** — publications created
through the ordinary publish path with a preview flag: reserved preview
label namespace; **excluded from ordering/`latest`/default/switcher/banner**
(each exclusion an acceptance case, asserted against
[11](11-reader-version-switcher.md)/[12](12-non-default-version-banner.md)'s
landed surfaces); never enters streams, never auto-enables; **disabled on
PR close** (a `pull_request: closed` workflow in the protected context calls
the disable) with a TTL-based disable as backstop (design gate); retained,
never deleted; inherits the project's reader gate when
[41](41-read-access-gating-login-required-projects.md) has landed.






**Preview origin isolation (adversarial finding 9 — mandated outcome, the
mechanism a design gate):** preview content is untrusted contributor HTML
and must never share an origin with production serving, the `/manage` admin
([`server.py:304–308`](../doc_hosting/server.py) mounts it on the serving
origin today), or reader sessions:

- previews are served on a **separate origin** from production docs and
  the admin (design gate, proposed: a dedicated preview hostname routed to
  the service, with preview labels reachable only through it);
- **cookie scoping:** admin and reader-session cookies are scoped to the
  production origin (host-only `Domain`/`SameSite` attributes) and are
  **never sent to the preview origin**; preview responses themselves set
  no cookies;
- **CSP:** preview responses carry a restrictive Content-Security-Policy
  (design gate, proposed: sandbox-style restrictions) as hardening on top
  of the isolation.

The isolation is the mandated outcome; only the concrete mechanism is
gated. **Consistency with the dedicated-origins ruling (adversarial review
round 3):** previews are untrusted content and are served on the preview
origin — **never on any public project's shared docs host, never on a
gated project's dedicated content origin, and never on the control-plane
host** ([03](03-project-ownership-and-maintainer-model.md)/[24](24-tls-and-external-ingress-posture.md)'s
separation, [41](41-read-access-gating-login-required-projects.md)'s
dedicated gated origins, and the owner-approved CORE-FUNC-1 layout
refinement all hold unchanged); the preview origin is one more distinct
origin in the same separation contract.

## Scope

1. The two workflows (the untrusted `pull_request` build workflow; the
   trusted `workflow_run` publish workflow with the five verifications),
   dogfooded on this repository.
2. The serving-side preview publication class: the reserved preview label
   namespace, the preview flag's serving exclusions, the PR-close disable
   workflow + TTL backstop, retention (never deleted), and the reader-gate
   inheritance (soft, recorded). **Preview-origin semantics (adversarial
   review round 4):** this plan owns the **preview namespace's origin
   binding** — the preview host is its own distinct origin (never a
   public docs host, never a gated project's dedicated origin, never the
   control-plane host) — and where a **gated** project's preview must be
   reader-gated, the binding is **[41](41-read-access-gating-login-required-projects.md)'s
   dedicated-origin contract, applied by its later landing** (41 is
   earlier in both origin-contract ownership **and numbering** (41 <
   42) — but the respect is **conditional on 41 having landed**:
   42's landing must respect the 41 dedicated-origin contract only
   where 41 has already landed, and otherwise provisions its own
   preview origin under the same separation; the interplay is recorded
   in both plans' coordination notes, never a hard edge in either
   direction).
3. The maintainers' enable surface (per-project preview setting — M8 tier
   via [07](07-operation-authorization-enforcement.md)'s table, audited).

## Non-goals

- Adding a `pull_request` trigger to the **publish workflow**
  ([14](14-publish-triggers-on-merge-and-tag.md)'s non-goal stands; PR runs
  of the publish job never exist).
- Generalizing the build workflow into the Sphinx Stack (an **external
  commitment recorded in D7(e)**; the pinned acceptance contract here is
  stack-agnostic — the trusted job consumes any built artifact through the
  same handoff).
- Any change to the publication path's credential model (previews publish
  through the ordinary pair inside the protected environment).

## Proposed approach

Implement the two workflows exactly as the pinned contract specifies (the
untrusted build holds no credentials; the trusted job's five verifications
run before any publish, and it never checks out PR code); extend the
publication model with the preview class (reserved label namespace,
serving exclusions, PR-close/TTL disable, retention); dogfood both on this
repository with recorded end-to-end and negative evidence. The D7(e)
external note is recorded — the stack-side generalization is never a
dependency of this plan's landing.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 05, 07, 11, 12, 14 — the source record; the tier; the surfaces whose exclusions it asserts; the protected boundary its trusted job runs inside.
- Ordering note: prerequisites 05/07/11/12/14 (and their chains, including
  [08](08-minimal-publish-credential-cutover.md)) complete first — the
  LT sequence lands last and never weakens 01–08's guarantees. Soft:
  [41](41-read-access-gating-login-required-projects.md) (gated previews
  interplay — recorded either way). No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).
- Coordination (soft): D7(e)'s external interface note (the stack-side
  generalization — recorded in the decision record, never a dependency).

## Affected components

`.github/workflows/` (the two preview workflows — execution-time workflow
work), `doc_hosting/registry/models.py` (the preview publication class:
reserved label namespace, preview flag, retention), `doc_hosting/registry/services.py`
(the preview serving exclusions; the PR-close/TTL disable; the enable
setting + tier check), `doc_hosting/server.py` (the preview class's serving
path), `tests/unit/`.

## Data model change & development-reset expectation

Schema change: the preview publication class (reserved label namespace,
preview flag, retention state). Additive on fresh state; no backfill
proposed or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- **The pinned handoff is the controlling security artifact for previews:**
  credentials exist only in the default-branch-context trusted job behind
  the protected environment; untrusted PR code never meets a credential;
  identity, artifact, and destination are verified against run context and
  the API, never artifact content.
- The untrusted build workflow's fork runs follow GitHub's
  outside-collaborator approval semantics **in addition to** gate G7's
  environment approval for the trusted job.
- The preview class never enters streams, never auto-enables, never
  affects ordering/`latest`/default/switcher/banner — each exclusion an
  acceptance case.
- Previews are **retained, never deleted** (the PR-close and TTL
  mechanisms disable; they do not delete).
- **Preview origin isolation:** untrusted preview content shares no origin
  with production serving, `/manage`, or reader sessions; admin/reader
  cookies never reach the preview origin; preview responses carry the
  CSP and set no cookies.

## Rollback

Plain revert + reset for the serving class (additive; the preview class's
absence restores today's serving); **workflow revert for the consumer**
(triggers disabled; environment scoping retained per standing rule 1 — the
trusted job's environment approvals and the untrusted build's
no-credentials posture are guards in the rule-1 sense: retained, or the
workflows are disabled first and the negatives proven).

## Testing plan

**Ordering note:** the end-to-end evidence is recorded on this repository at
this plan's own landing (after prerequisites 05/07/11/12/14); the recorded
runs state the exact commit. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- **End-to-end (recorded on this repository):** PR build → preview URL serves
  (gated per project policy) → PR close → preview 404s (retained, never
  deleted).
- **Negative tests (required):**
  - a **same-name workflow on a fork/attacker repository** — the
    repository-policy check rejects (source-workflow-identity and
    head-repository verification);
  - an **artifact from a different run** — the run-ID binding rejects;
  - **artifact-embedded destination/identity** — ignored/rejected
    (destination and credentials derive from configuration/run context
    only);
  - a **fork PR without the recorded approval** — the environment gate
    blocks the trusted job (gate G7's recorded value);
  - **the fork build job receives no credentials** (the extended
    hostile-collaborator oracle — the untrusted workflow's logs show zero
    secret availability, fork run or not);
  - **spoofed PR metadata** — the API re-check rejects.
- **Serving-exclusion cases (required):** previews never appear in version
  listings/switcher/banner (asserted against
  [11](11-reader-version-switcher.md)/[12](12-non-default-version-banner.md)'s
  landed surfaces); previews never enter streams and never auto-enable.
- **Origin-isolation negatives (required):** preview content cannot read
  `/manage` (a cross-origin request from the preview origin is blocked,
  and no admin cookie is sent to the preview origin); preview content
  cannot access reader-session cookies (host-only scoping; preview
  responses set no cookies); preview responses carry the recorded CSP.
- Unit: the PR-close disable and the TTL backstop both disable (retention
  asserted — nothing is deleted); the preview enable setting is
  maintainer+staff tier, audited, fail-closed otherwise.
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] **End-to-end recorded on this repository:** PR build → preview URL
      serves (gated per project policy) → PR close → preview 404s
      (retained).
- [ ] **All six negative classes pass:** same-name workflow on a
      fork/attacker repository (repository-policy check rejects); artifact
      from a different run (run-ID binding rejects); artifact-embedded
      destination/identity (ignored/rejected); fork PR without the recorded
      approval (environment gate blocks — gate G7); the fork build job
      receives no credentials (extended hostile-collaborator oracle);
      spoofed PR metadata (API re-check rejects).
- [ ] The trusted job **never checks out PR code**; the artifact is fetched
      by run ID via the API; the pair comes only from the protected
      environment.
- [ ] Previews never appear in version listings/switcher/banner (asserted
      against 11/12's landed surfaces); never enter streams; never
      auto-enable; disabled on PR close with the TTL backstop; retained,
      never deleted.
- [ ] **Preview origin isolation:** preview content shares no origin with
      production serving, `/manage`, or reader sessions (a separate preview
      origin per the design gate); admin/reader cookies never reach the
      preview origin; preview responses carry the CSP and set no cookies.
- [ ] The maintainers' preview enable setting is maintainer+staff tier,
      audited (M8 via 07's table).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The recorded end-to-end run (this repository: PR → preview serve → close →
404); all six negative-test run logs; the serving-exclusion assertions
against 11/12's landed surfaces; the PR-close/TTL disable records; gate G7's
recorded value; audit samples for the enable setting.
