# Plan 17 — Custom build commands

## Status

Proposed — not implemented.

## Traceability

PB-5, RC-6 (part).

## Background & evidence

- PB-5 (Partial): "The publisher can ingest output from any pre-run builder
  via `--build-dir`" — verified: [`scripts/publish.py:201–206`](../scripts/publish.py)
  (`--build-dir`, required). "but the supplied workflow hard-codes its Sphinx
  command and exposes no custom-build setting" — verified:
  [`.github/workflows/publish-docs.yaml:36–37`](../.github/workflows/publish-docs.yaml)
  runs a fixed `sphinx-build -b dirhtml` invocation.

## Decision gates

None.

## Goal & bounded outcome

The supplied workflow accepts a configurable build command (and build-output
directory) per publish run instead of the hard-coded Sphinx invocation, while
the publisher remains builder-agnostic (it already only consumes `--build-dir`).
Bounded: workflow configuration only; no publisher or server change.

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
   existing quadrant and structure).

## Non-goals

- Server-side changes of any kind.
- Installing arbitrary system packages for custom builders (runners' own
  setup is the caller's concern; the workflow change is the command only).
- The trust-boundary redesign — this plan *consumes* [13](13-publish-triggers-on-merge-and-tag.md)'s
  gate rather than modifying it (see Security).

## Proposed approach

One build step whose command comes from the chosen setting, defaulting to the
current invocation. The option's storage (input vs. variable) decides whether
trusted maintainers or dispatchers control it — recorded with the review, and
the security section below applies to both variants.

## Dependencies & coordination

- Hard dependencies: [05](05-project-modification-authorization.md) — **this
  plan lands exclusively after the group (post-cutover), the same
  proven-boundary structure as plan `16`.** Its custom-build command
  executes inside the publishing job that holds the credentials, so the
  credential-boundary acceptance can only be asserted inside **05's proven,
  fail-closed environment-scoped boundary** (landed and passed before this
  plan lands); before 05 the credentials are repository secrets readable by
  any unprotected-branch workflow ([13](13-publish-triggers-on-merge-and-tag.md)'s
  verified background), so the acceptance cannot pass there. When
  [13](13-publish-triggers-on-merge-and-tag.md) has landed, its stronger full
  protected-ref gate is inherited.
- Coordination (soft): [13](13-publish-triggers-on-merge-and-tag.md) and
   [14](14-regex-branch-tag-discovery.md) (untrusted-command interaction —
   their gates must be re-validated against this feature);
   [11](11-pdf-publishing-and-serving.md) and
   [16](16-multi-project-repository-publishing.md) (workflow-shape alignment).

## Affected components

`.github/workflows/publish-docs.yaml`, `docs/how-to/publish-documentation.rst`
(option documentation). `scripts/publish.py` unchanged.

## Data model change & development-reset expectation

N/A — workflow configuration and documentation only.

## Security considerations

- **Untrusted-command interaction with [13](13-publish-triggers-on-merge-and-tag.md)'s
  secrets policy (required):** a custom build command executes in the runner
  with the publishing job's environment. The secrets-availability policy must
  therefore treat the build command as trusted-input-or-sandboxed: either the
  setting is changeable only under 13's workflow change control (protection
  rules evidence), or the build step runs without the publish credentials in
  environment (publish step receives secrets only after the build succeeds).
  The review records which variant ships; both must keep PR, fork, and
  outside-boundary
  runs secret-free.
- Fail closed: an unset/empty custom command falls back to the default build,
  never to a shell of attacker-chosen text from untrusted input.
- No credentials are printed by the build step (standard masking; no custom
  echo of environment).

## Rollback

Revert the workflow and docs commits; the fixed Sphinx command returns. No
data implications.

## Testing plan

**Rollout execution: after-group (exclusively post-cutover).** The
credential-boundary negative below runs **only after
[05](05-project-modification-authorization.md)'s proven environment boundary
has landed** — before it the credentials are repository secrets and the
acceptance cannot pass; when
[13](13-publish-triggers-on-merge-and-tag.md) has landed, its stronger full
protected-ref gate is inherited by the same assertion.

- Workflow-level: a run with a custom command produces the expected output
  directory and publishes it (e.g., a different Sphinx builder or a trivial
  alternative builder fixture) — under the cutover pair.
- Workflow-level: a run without the override is byte-identical to today's
  behavior.
- **Negative evidence (required, post-cutover only):** a PR, fork, or
  outside-boundary run with an attempted custom command receives **no**
  publish credential (run logs) — asserted inside 05's proven boundary,
  never against repository-secret scope.
- Docs build/lint checks per repository tooling for the how-to edit
  (the documentation checks workflow covers spelling/links).

## Acceptance criteria

- [ ] A configured custom build command replaces the fixed Sphinx command and
      its output publishes via `--build-dir`.
- [ ] With no override, the workflow behaves exactly as today.
- [ ] The chosen trust variant is evidenced **post-cutover only, inside
      [05](05-project-modification-authorization.md)'s proven environment
      boundary**: PR, fork, and outside-boundary runs receive no publish
      credentials even with custom commands in play (with
      [13](13-publish-triggers-on-merge-and-tag.md)'s stronger gate inherited
      once it lands); never against repository-secret scope.
- [ ] The how-to documentation describes the setting accurately.
- [ ] `uv run pytest` is green (nothing server-side changed).

## Validation evidence to attach on execution

The setting-variant decision record; positive and negative workflow run
evidence; docs-check results for the how-to edit.
