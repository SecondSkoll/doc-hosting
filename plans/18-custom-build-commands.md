# Plan 18 — Custom build commands

## Status

Proposed — not implemented.

**Plan type:** Engineering. **Lineage:** formerly plan 17 (renumbered and
amended in the updated-requirements replan; the how-to addition names the
stack-supported profiles per A15).

## Traceability

**Requirements (updated):** CORE-CONF-9, CORE-FUNC-3 (the build-variant
half).

**Register:** A15 (the stack-profile naming). **Legacy IDs:** PB-5, RC-6
(part) — historical cross-reference only (the old assessment basis is a
deleted working-tree file; state at git `133a78f`).

## Background & evidence

- PB-5 (Partial): "The publisher can ingest output from any pre-run builder
  via `--build-dir`" — verified: [`scripts/publish.py:201–206`](../scripts/publish.py)
  (`--build-dir`, required). "but the supplied workflow hard-codes its Sphinx
  command and exposes no custom-build setting" — verified:
  [`.github/workflows/publish-docs.yaml:36–37`](../.github/workflows/publish-docs.yaml)
  runs a fixed `sphinx-build -b dirhtml` invocation.
- CORE-CONF-9 (verbatim, `updated-requirements.md:40`): "A maintainer can
  customise the build process of their documentation using **Sphinx Stack
  supported processes**" — the named stack-supported profiles are:
  `dirhtml` (the current default invocation) and **latexpdf via
  [`docs/Makefile`](../docs/Makefile)** (the `pdf` target, exercised by
  [13](13-pdf-publishing-serving-and-reader-affordance.md)); the arbitrary
  custom command remains the escape hatch (a superset), with the profile
  names recorded in the how-to documentation (A15).

## Decision gates

None.

## Goal & bounded outcome

The supplied workflow accepts a configurable build command (and build-output
directory) per publish run instead of the hard-coded Sphinx invocation, while
the publisher remains builder-agnostic (it already only consumes
`--build-dir`). Bounded: workflow configuration only; no publisher or server
change.

## Scope

1. A custom-build setting in the workflow (dispatch input and/or
   repository-variable-driven default — engineering option settled at review)
   that replaces the build step's command, with the output directory fed to
   `scripts/publish.py --build-dir` accordingly.
2. The default stays the current Sphinx dirhtml command when no override is
   set (today's behavior preserved).
3. Documentation of the setting lands with the feature (the repo's how-to
   guidance for publishers — see
   [`docs/how-to/publish-documentation.rst`](../docs/how-to/publish-documentation.rst)
   — gains the custom-build option as a how-to item, matching that page's
   existing quadrant and structure, **naming the stack-supported profiles
   (`dirhtml`; `latexpdf` via `docs/Makefile`) with the arbitrary command as
   the escape hatch** — A15).

## Non-goals

- Server-side changes of any kind.
- Installing arbitrary system packages for custom builders (runners' own
  setup is the caller's concern; the workflow change is the command only).
- The trust-boundary redesign — this plan *consumes* [14](14-publish-triggers-on-merge-and-tag.md)'s
  gate rather than modifying it (see Security).

## Proposed approach

One build step whose command comes from the chosen setting, defaulting to the
current invocation. The option's storage (input vs. variable) decides whether
trusted maintainers or dispatchers control it — recorded with the review, and
the security section below applies to both variants.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 08 — the custom-build job runs only inside its proven environment boundary.
- Ordering note: prerequisite 08 completes first; the credential-boundary
  negative below runs **only inside 08's proven environment boundary** —
  never against repository-secret scope. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering
  contract).
- Coordination (soft): [14](14-publish-triggers-on-merge-and-tag.md) and
  [15](15-regex-branch-tag-discovery.md) (untrusted-command interaction —
  their gates must be re-validated against this feature);
  [13](13-pdf-publishing-serving-and-reader-affordance.md) and
  [17](17-multi-project-repository-publishing.md) (workflow-shape alignment).

## Affected components

`.github/workflows/publish-docs.yaml`, `docs/how-to/publish-documentation.rst`
(option documentation). `scripts/publish.py` unchanged.

## Data model change & development-reset expectation

N/A — workflow configuration and documentation only.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- **Untrusted-command interaction with [14](14-publish-triggers-on-merge-and-tag.md)'s
  secrets policy (required):** a custom build command executes in the runner
  with the publishing job's environment. The secrets-availability policy must
  therefore treat the build command as trusted-input-or-sandboxed: either the
  setting is changeable only under 14's workflow change control (protection
  rules evidence), or the build step runs without the publish credentials in
  environment (publish step receives secrets only after the build succeeds).
  The review records which variant ships; both must keep PR, fork, and
  outside-boundary runs secret-free.
- Fail closed: an unset/empty custom command falls back to the default build,
  never to a shell of attacker-chosen text from untrusted input.
- No credentials are printed by the build step (standard masking; no custom
  echo of environment).

## Rollback

Revert the workflow and docs commits; the fixed Sphinx command returns. No
data implications.

## Testing plan

**Ordering note:** the credential-boundary negative below runs **only after
[08](08-minimal-publish-credential-cutover.md)'s proven environment boundary
has landed** (inside it, never against repository-secret scope); when
[14](14-publish-triggers-on-merge-and-tag.md) has landed, its stronger full
protected-ref gate is inherited by the same assertion. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering
contract).

- Workflow-level: a run with a custom command produces the expected output
  directory and publishes it (e.g., a **named stack-supported profile**
  such as the `latexpdf` target via `docs/Makefile`, or a trivial
  alternative builder fixture) — under the cutover pair.
- Workflow-level: a run without the override is byte-identical to today's
  behavior.
- **Negative evidence (required, inside the proven boundary):** a PR, fork, or
  outside-boundary run with an attempted custom command receives **no**
  publish credential (run logs).
- Docs build/lint checks per repository tooling for the how-to edit
  (the documentation checks workflow covers spelling/links) — including
  the stack-profile naming (A15).

## Acceptance criteria

- [ ] A configured custom build command replaces the fixed Sphinx command and
      its output publishes via `--build-dir`; the stack-supported profiles
      (`dirhtml`, `latexpdf` via `docs/Makefile`) are named in the how-to
      with the arbitrary command as the escape hatch (A15).
- [ ] With no override, the workflow behaves exactly as today.
- [ ] The chosen trust variant is evidenced **inside
      [08](08-minimal-publish-credential-cutover.md)'s proven environment
      boundary**: PR, fork, and outside-boundary runs receive no publish
      credentials even with custom commands in play (with
      [14](14-publish-triggers-on-merge-and-tag.md)'s stronger gate inherited
      once it lands); never against repository-secret scope.
- [ ] The how-to documentation describes the setting accurately.
- [ ] `uv run pytest` is green (nothing server-side changed).

## Validation evidence to attach on execution

The setting-variant decision record; positive and negative workflow run
evidence; docs-check results for the how-to edit.
