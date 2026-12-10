# Plan 11 — PDF publishing and serving

## Status

Proposed — not implemented.

## Traceability

SV-2, RC-6 (part).

## Background & evidence

- SV-2 (Partial): "The publisher includes arbitrary build files, and serving
  infers `.pdf`'s media type" — verified: `build_manifest`
  ([`scripts/publish.py:89–101`](../scripts/publish.py)) walks the build dir
  and declares every file; `_fetch_object`
  ([`doc_hosting/server.py:154–165`](../doc_hosting/server.py)) infers media
  types via `mimetypes.guess_type`. "A PDF build target exists, but the
  supplied publish workflow builds only `dirhtml`; there is no PDF-enable
  setting or workflow that publishes a PDF alongside HTML" — verified:
  [`docs/Makefile:163–179`](../docs/Makefile) (`pdf-prep: install` at `:163`,
  `pdf:` at `:174`, latexpdf via `SPHINX_BUILD -M latexpdf`);
  [`publish-docs.yaml:33–56`](../.github/workflows/publish-docs.yaml) runs
  only `sphinx-build -b dirhtml` and publishes `docs/_build/dirhtml`.

## Decision gates

None.

## Goal & bounded outcome

When PDF publishing is enabled for a publish run, the workflow builds the PDF
with the repository's existing Makefile target and publishes it alongside the
HTML tree, and serving returns it with the correct media type. Bounded: one
enable setting, one build step, one publish-path decision; the end-to-end
*validation* of a PDF publish is [23](23-pdf-publish-validation.md)'s.

## Scope

1. PDF-enable setting: a workflow-level input (default off) that switches the
   docs workflow's build step between the current dirhtml-only run and
   dirhtml+PDF via `uv run make -C docs pdf`, using the existing Makefile entry point (the
   repository's build entry point is preserved, per tooling conventions).
2. Build wiring: the PDF output path the Makefile produces
   (`$(DOCS_BUILDDIR)` — the target moves generated `*.pdf` files out of the
   `latex/` tree) must land where the publisher's manifest walk picks it up;
   the exact placement (inside the dirhtml tree vs. a sibling publish step
   with its own `--build-dir`) is an engineering option settled at review —
   both must keep the PDF under the publication's key prefix so the same
   membership/contract rules apply.
3. Serving: no change expected (`mimetypes` already maps `.pdf`); add a
   regression test asserting `application/pdf` on a served PDF object.
4. PDF-only page prerequisites: the `pdf-prep` target's system packages
   (`DOCS_PDFPACKAGES`) are a build-environment requirement the workflow must
   install; recorded in the workflow, not in serving.

## Non-goals

- Validating an actual PDF publish end-to-end — [23](23-pdf-publish-validation.md) (dep on this plan).
- Custom build *commands* generally — [17](17-custom-build-commands.md).
- Multi-project workflow extension — [16](16-multi-project-repository-publishing.md).
- Any per-project server-side PDF generation (PDFs are built by the docs
  workflow, never by doc-hosting).

## Proposed approach

Add the enable input and a conditional build step to
`.github/workflows/publish-docs.yaml`; keep `scripts/publish.py` unchanged
(the manifest walk already includes whatever the build directory holds). The
placement option (inside the HTML tree vs. separate `--build-dir` publish)
interacts with [16](16-multi-project-repository-publishing.md)'s workflow
shape — decide both reviews together where they conflict.

## Dependencies & coordination

- Hard dependencies: none.
- Coordination (soft): [17](17-custom-build-commands.md) (the PDF step is one
  instance of a configurable build step — design for extension);
  [16](16-multi-project-repository-publishing.md) (per-project enable shape);
  [23](23-pdf-publish-validation.md) executes after this lands.

## Affected components

`.github/workflows/publish-docs.yaml`, possibly `docs/Makefile` only if the
placement option requires an output-path tweak (preserving the existing
targets), `tests/unit/` (serving media-type regression). `scripts/publish.py`
unchanged.

## Data model change & development-reset expectation

N/A — no schema change; PDFs are ordinary objects in the publication's
manifest and follow [01](01-serving-publication-gating-and-version-enablement.md)'s
membership rules unchanged.

## Security considerations

- The workflow's existing secrets-exposure posture is unchanged: PDFs flow
  through the same presigned-URL publish path; no S3 credentials in the
  workflow (verified current state, `publish-docs.yaml:40–50`).
- No reader-facing behavioral risk: an unpublished PDF (not in the manifest)
  is unservable once 01's gate is live.

## Rollback

Revert the workflow/build-step commits. Served state is unaffected (PDFs are
objects like any other); no data implications.

## Testing plan

**Rollout execution: before-group or after-group (a PDF-enabled publish
publishes — never inside the `{04, 05}` deployment window; the
[README](README.md) rollout contract).** The serving and media-type checks
are **state-aware**: against the pre-01 baseline a fresh publish serves
immediately (no enablement state exists — unaffected as written); once
[01](01-serving-publication-gating-and-version-enablement.md) has landed, a
fresh publish starts **disabled** (D2 rule 1), so **an explicit authorized
enablement precedes every serve/media-type assertion** — and the recorded
run states which state applied.

- Unit (serving): a `.pdf` object in a **published, explicitly enabled**
  manifest serves with media type `application/pdf` (regression for the
  inferred mapping; the enablement step per the state above).
- Workflow-level: with the enable input off, the workflow builds dirhtml only
  (unchanged behavior); with it on, the build step produces the PDF —
  verified in [23](23-pdf-publish-validation.md)'s execution (this plan ships
  the wiring; its CI-visible test is the unit regression plus a workflow lint
  if tooling exists).
- The placement option decision is recorded with the manifest-membership
  implication stated.

## Acceptance criteria

- [ ] With PDF publishing enabled, a publish's manifest includes the built PDF
      at its decided location and the object serves with `application/pdf` —
      **after the explicit authorized enablement once
      [01](01-serving-publication-gating-and-version-enablement.md) has
      landed** (immediately only on the pre-01 baseline; the recorded run
      states which applied).
- [ ] With it disabled, the workflow's behavior is byte-identical to today's
      dirhtml-only run.
- [ ] The PDF is servable only under the same membership rules as HTML
      (non-member PDF key ⇒ 404 once 01 is live).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The placement-option decision record; CI link with the media-type regression;
[23](23-pdf-publish-validation.md)'s end-to-end run once executed.
