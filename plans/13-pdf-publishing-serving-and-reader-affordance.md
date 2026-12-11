# Plan 13 — PDF publishing, serving and reader affordance

## Status

Proposed — not implemented.

**Plan type:** Engineering. **Lineage:** formerly plan 11 (renumbered and
amended in the updated-requirements replan; the reader affordance — A17 —
is owned here, moved from the revision-2 set's switcher).

## Traceability

**Requirements (updated):** CORE-CONF-12, CORE-FUNC-7; supports
CORE-CONF-9 (the latexpdf profile — one stack-supported process).

**Register:** A17 (the PDF discoverability affordance).
**Legacy IDs:** SV-2, RC-6 (part) — historical cross-reference only (the
old assessment basis is a deleted working-tree file; state at git
`133a78f`).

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
- CORE-FUNC-7 (verbatim, `updated-requirements.md:27`): "A reader can easily
  see and download a PDF of the documentation version they are viewing, if a
  PDF is configured to be served for that version" — the *see* half (a
  per-version reader affordance in the served surface) is owned here; the
  publish/serve wiring below is its prerequisite.

## Decision gates

None.

## Goal & bounded outcome

When PDF publishing is enabled for a publish run, the workflow builds the PDF
with the repository's existing Makefile target and publishes it alongside the
HTML tree, and serving returns it with the correct media type; and a reader
of a PDF-enabled version's HTML pages sees a clearly labeled link to that
version's PDF. Bounded: one enable setting, one build step, one
publish-path decision, one reader affordance; the end-to-end *validation*
of a PDF publish is [35](35-pdf-publish-validation.md)'s.

**The reader affordance (A17):** when a version is PDF-enabled and a PDF
object is in its manifest, a reader of that version's HTML pages sees a
clearly labeled link to the PDF — delivered through the
serve-time-injection-vs-theme-component mechanism decision this plan records
(aligned at review with [11](11-reader-version-switcher.md)/[12](12-non-default-version-banner.md)'s
shared surface; **PDF objects themselves are never injected** — only the
HTML pages gain the link).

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
4. **Reader affordance (this plan's scope):** a served HTML page of a
   PDF-enabled version exposes a clearly labeled, working link to that
   version's PDF (the manifest's PDF object under the publication's key
   prefix); the affordance follows the injection-vs-theme-component decision
   recorded at review (shared surface with
   [11](11-reader-version-switcher.md)/[12](12-non-default-version-banner.md));
   PDF-disabled versions show no link; **non-HTML responses are never
   modified**.
5. PDF-only page prerequisites: the `pdf-prep` target's system packages
   (`DOCS_PDFPACKAGES`) are a build-environment requirement the workflow must
   install; recorded in the workflow, not in serving.

## Non-goals

- Validating an actual PDF publish end-to-end — [35](35-pdf-publish-validation.md)
  (hard dependency on this plan).
- Custom build *commands* generally — [18](18-custom-build-commands.md).
- Multi-project workflow extension — [17](17-multi-project-repository-publishing.md).
- Any per-project server-side PDF generation (PDFs are built by the docs
  workflow, never by doc-hosting).

## Proposed approach

Add the enable input and a conditional build step to
`.github/workflows/publish-docs.yaml`; keep `scripts/publish.py` unchanged
(the manifest walk already includes whatever the build directory holds).
The placement option (inside the HTML tree vs. separate `--build-dir`
publish) interacts with [17](17-multi-project-repository-publishing.md)'s
workflow shape — decide both reviews together where they conflict. The
affordance rides the same delivery-mechanism decision as the switcher and
banner (one recorded review note covering the shared surface; the affordance
renders only for PDF-enabled versions).

## Dependencies & coordination

- **Prerequisites (hard dependencies):** none.
- Ordering note: this plan has no prerequisites (placed by theme where soft
  coordinations are satisfiable); a PDF-enabled publish exercises the
  publication path under whichever credential model is live at execution —
  **state-aware pre/post-[08](08-minimal-publish-credential-cutover.md)**
  (before plan 08 the legacy pair, after it the cutover pair), and the
  recorded run states which applied. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).
- Coordination (soft): [18](18-custom-build-commands.md) (the PDF step is one
  instance of a configurable build step — design for extension);
  [17](17-multi-project-repository-publishing.md) (per-project enable
  shape); [11](11-reader-version-switcher.md)/[12](12-non-default-version-banner.md)
  (the shared delivery surface for the affordance);
  [35](35-pdf-publish-validation.md) executes after this lands (hard edge,
  recorded there).

## Affected components

`.github/workflows/publish-docs.yaml`, possibly `docs/Makefile` only if the
placement option requires an output-path tweak (preserving the existing
targets), the chosen delivery surface for the affordance (a serving-layer
injection helper in `doc_hosting/server.py` or a theme component),
`tests/unit/` (serving media-type regression; affordance rendering).
`scripts/publish.py` unchanged.

## Data model change & development-reset expectation

N/A — no schema change; PDFs are ordinary objects in the publication's
manifest and follow [01](01-serving-publication-gating-and-version-enablement.md)'s
membership rules unchanged.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The workflow's existing secrets-exposure posture is unchanged: PDFs flow
  through the same presigned-URL publish path; no S3 credentials in the
  workflow (verified current state, `publish-docs.yaml:40–50`).
- No reader-facing behavioral risk: an unpublished PDF (not in the manifest)
  is unservable once 01's gate is live.
- The affordance's injected link must escape every dynamic value (labels,
  paths) exactly as [12](12-non-default-version-banner.md)'s injection
  conventions require; PDF objects themselves are never injected or
  modified.

## Rollback

Revert the workflow/build-step and affordance commits. Served state is
unaffected (PDFs are objects like any other); no data implications.

## Testing plan

**Ordering note (state-aware):** a PDF-enabled publish publishes under
whichever credential model is live at execution — before
[08](08-minimal-publish-credential-cutover.md) the legacy pair, after it the
cutover pair — and the serving/media-type/affordance checks are
**state-aware**: against the pre-01 baseline a fresh publish serves
immediately; once [01](01-serving-publication-gating-and-version-enablement.md)
has landed, a fresh publish starts **disabled** (D2 rule 1), so **an
explicit authorized enablement precedes every serve/media-type/affordance
assertion** — and the recorded run states which state applied. No coupled-landing mechanism of any kind exists (the [README](README.md)
ordering contract).

- Unit (serving): a `.pdf` object in a **published, explicitly enabled**
  manifest serves with media type `application/pdf` (regression for the
  inferred mapping; the enablement step per the state above).
- Unit (**affordance — A17**): a served HTML page of a **PDF-enabled**
  version exposes a clearly labeled, working link to that version's PDF
  (the link fetches the PDF with `application/pdf`); a **PDF-disabled**
  version's page shows **no** PDF link; a **non-HTML** response (a PDF
  object, an asset) is byte-identical with and without the feature.
- Workflow-level: with the enable input off, the workflow builds dirhtml only
  (unchanged behavior); with it on, the build step produces the PDF —
  verified in [35](35-pdf-publish-validation.md)'s execution (this plan ships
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
- [ ] **The reader affordance (A17):** a served HTML page of a PDF-enabled
      version exposes a working PDF link; PDF-disabled versions show none;
      non-HTML responses are byte-identical.
- [ ] With PDF publishing disabled, the workflow's behavior is byte-identical
      to today's dirhtml-only run.
- [ ] The PDF is servable only under the same membership rules as HTML
      (non-member PDF key ⇒ 404 once 01 is live).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The placement-option and delivery-mechanism decision records (the latter
shared with 11/12); CI link with the media-type regression and the
affordance rendering tests; [35](35-pdf-publish-validation.md)'s end-to-end
run once executed.
