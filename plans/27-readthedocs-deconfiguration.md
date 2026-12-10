# Plan 27 — Read the Docs deconfiguration (GD-2)

## Status

Proposed — not implemented.

## Traceability

GD-2 (RTD deconfiguration); PB-2 covers this repository's RTD configuration
(the downstream-owners guide is
[18](18-transition-guide-rtd-migration.md)'s scope).

## Background & evidence

User clarification (binding, exact):

> "This project is not currently deployed. Disregard all legacy systems, and delete them where you can."

RTD remains configured for this repository (the assessment's PB-2 evidence):
the tracked [`.readthedocs.yaml`](../.readthedocs.yaml) (v2: Sphinx
`dirhtml` build of `docs/conf.py`, warnings as errors), the automation
mention at [`DESIGN.md:165`](../DESIGN.md) ("**Read the Docs**
(`.readthedocs.yaml`) builds the Sphinx documentation…"), and three
RTD-specific branches in [`docs/conf.py`](../docs/conf.py) that this
repository's own builds do not rely on for local/CI publishing:
`ogp_site_url` from `READTHEDOCS_CANONICAL_URL` (`:12`), `html_baseurl`
from `READTHEDOCS_CANONICAL_URL` (`:15`), and the `READTHEDOCS` conditional
setting `markdown_http_base` (`:44–45`).

**Classification: conditionally obsolete.** The repo-local configuration is
present and verified, but whether the *external* Read the Docs project for
this repository is still active "is not verifiable from the repo" — hence
verify-then-remove, not unconditional removal. If this repository's
documentation is now hosted by doc-hosting itself, the RTD configuration is
a legacy system under the user directive and is removed; otherwise it is
retained with a recorded reason.

## Decision gates

None. (No product decision is invented either way — the outcome follows the
external verification evidence.)

## Goal & bounded outcome

Either (a) verified external confirmation arrives that the RTD project for
this repository is disabled or that doc-hosting is the documentation host —
and the repo-local RTD configuration is removed with a zero-reference sweep;
or (b) verification fails — and the configuration is retained with the
retention rationale recorded in this plan's resolution notes. Bounded: this
repository's configuration only; downstream projects' RTD usage is untouched.

## Scope

1. **Prerequisite evidence (rechecked immediately before execution):**
   external confirmation that the RTD project for this repository is disabled
   or that doc-hosting is the documentation host (e.g., a disabled-project
   status or the service serving this documentation). Record what was checked
   and when.
2. On confirmation, remove:
   - `.readthedocs.yaml` (the v2 build configuration — removing it
     deconfigures hosted builds; per RTD tooling conventions this is a
     repository-side change only and never touches external project
     administration beyond the verified evidence above);
   - the `DESIGN.md:165` automation mention (the automation list no longer
     includes RTD);
   - the three RTD-specific `docs/conf.py` branches (`:12`, `:15`,
     `:44–45`) — **assessed, then removed as part of deconfiguration, or
     retained with a concrete recorded reason** (e.g., a downstream or
     tooling dependency the assessment surfaces at execution time). The
     non-RTD values those lines produce locally (site URL `/`, base URL `/`)
     are preserved so local/CI builds are unaffected.
3. **Zero-reference sweep (scoped):** a repository grep for repo-local RTD
   configuration using case-variant patterns — `readthedocs`,
   `READTHEDOCS`, `READTHEDOCS_CANONICAL_URL`, and "Read the Docs" in a
   configuration context — confirming no tracked configuration reference
   remains. The sweep **explicitly excludes**:
   - downstream transition-guide material ([18](18-transition-guide-rtd-migration.md)'s
     scope — its RTD vocabulary is the point);
   - requirement citations in `project-reqs.md`,
     `REQUIREMENTS_ASSESSMENT.md`, and the `plans/` traceability index
     (they describe the requirement/history, not configuration);
   - **upstream `*.readthedocs-hosted.com` / `.io` links, which do exist in
     tracked files** — `rockcraft.yaml:1,5` (upstream rockcraft
     documentation links) and `charm-development-best-practices.md:63,408`
     (an analysis report referencing a hosted docs site). These are
     unrelated upstream documentation links, **not** this repository's RTD
     configuration: they are never touched by this plan.
   - the untracked `sessions.txt`/`web/` (out of scope entirely).
4. If verification fails: change nothing; record the retention rationale
   (what was checked, what was inconclusive) as this plan's resolution note.

## Non-goals

- Any change to other projects' Read the Docs usage or accounts (external
  project administration is never touched).
- The downstream migration guide — [18](18-transition-guide-rtd-migration.md)
  (it must remain valid regardless of this plan's outcome).
- Touching upstream hosted-docs links (see the sweep exclusions).
- Any application-code change.

## Proposed approach

Verify-then-remove as sequenced above; the `conf.py` assessment (remove vs.
retain-with-reason) is a recorded engineering judgment made against evidence
at execution time — both outcomes are compliant if the reason is concrete and
the sweep is scoped exactly as defined.

## Dependencies & coordination

- Hard dependencies: none.
- Coordination (soft): [18](18-transition-guide-rtd-migration.md) (this
  repo's config vs. downstream guidance — the guide is written for
  downstream owners and stays RTD-vocabulary-complete);
  [11](11-pdf-publishing-and-serving.md)/[22](22-github-actions-publish-validation.md)
  (the repository's own publishing path is the surviving one, and their
  evidence may *support* the deconfiguration case — **but it cannot
  substitute for the prerequisite**: both run against disposable
  deployments, the service is not deployed, so neither can show that
  doc-hosting hosts this repository's documentation. The prerequisite
  remains external confirmation only).

## Affected components

`.readthedocs.yaml` (delete on confirmation), `DESIGN.md` (`:165` mention),
`docs/conf.py` (`:12`, `:15`, `:44–45`), and the sweep's evidence. Nothing
under application code.

## Data model change & development-reset expectation

N/A — configuration and documentation files only; no schema, no stored data,
no deletion of any live data (removing `.readthedocs.yaml` removes a build
configuration, and only after the verification gate passes).

## Security considerations

- No secrets are involved in any item (the RTD configuration contains no
  credentials — verified).
- Deconfiguration is fail-safe: if RTD still builds this repository's docs,
  the verification gate catches it *before* removal, and the failure path
  retains the configuration (no reader loses a documentation host).
- The sweep is read-only evidence; no excluded file is modified.

## Rollback

Revert the commit restoring `.readthedocs.yaml`, the `DESIGN.md` mention,
and the `conf.py` branches. No data implications.

## Testing plan

- The prerequisite-evidence note (what external state was verified, when).
- Documentation build still green locally and in CI after removal (the
  repository's existing docs checks — build with warnings as errors, links —
  prove the `conf.py` edits broke nothing).
- The scoped sweep's grep output (before/after) with the exclusion list
  applied and the upstream-links files shown untouched.
- `uv run pytest` green (nothing application-side changed).

## Acceptance criteria

- [ ] The external-verification prerequisite was rechecked immediately before
      execution, with the evidence recorded.
- [ ] On confirmation: `.readthedocs.yaml` is removed; `DESIGN.md:165` no
      longer lists RTD automation; each `conf.py` branch is removed or
      retained with a concrete recorded reason; the scoped zero-reference
      sweep passes.
- [ ] Or, on verification failure: nothing changed and the retention
      rationale is recorded.
- [ ] The upstream `*.readthedocs-hosted.com` links
      (`rockcraft.yaml:1,5`; `charm-development-best-practices.md:63,408`)
      are byte-identical before and after.
- [ ] The downstream guide ([18](18-transition-guide-rtd-migration.md)) and
      the requirement citations are untouched.
- [ ] Documentation checks and `uv run pytest` are green.

## Validation evidence to attach on execution

The verification-evidence note; before/after grep output (with exclusions
visible); docs-check run; the `conf.py` assessment record; on the retention
path, the rationale note.
