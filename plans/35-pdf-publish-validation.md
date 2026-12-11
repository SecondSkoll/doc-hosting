# Plan 35 — PDF publish validation

## Status

Proposed — not implemented.

**Plan type:** Validation. **Lineage:** formerly plan 23 (renumbered and
amended in the updated-requirements replan; the acceptance now also covers
[13](13-pdf-publishing-serving-and-reader-affordance.md)'s reader
affordance).

## Traceability

**Requirements (updated):** supports CORE-CONF-12 and CORE-FUNC-7 as recorded
evidence (the end-to-end PDF publish + the reader affordance's exercise).

**Legacy IDs:** VG-4 — historical cross-reference only (the old assessment
basis is a deleted working-tree file; state at git `133a78f`).

## Background & evidence

- VG-4: the old assessment's Limitations note "I did not run … a PDF
  publish." Verified context: the repository's PDF build path exists
  ([`docs/Makefile:163–179`](../docs/Makefile) — `pdf-prep` installs
  `DOCS_PDFPACKAGES`, `pdf` runs latexpdf and relocates the artifacts), but
  the supplied workflow never builds PDFs
  ([`.github/workflows/publish-docs.yaml:33–56`](../.github/workflows/publish-docs.yaml)
  is dirhtml-only until [13](13-pdf-publishing-serving-and-reader-affordance.md)'s
  wiring lands). The old assessment records no PDF-publish validation; this
  does not establish whether anyone has published a PDF by another route.

## Decision gates

None.

## Goal & bounded outcome

A recorded end-to-end PDF publication: with
[13](13-pdf-publishing-serving-and-reader-affordance.md)'s enable setting,
a publish run includes a built PDF in its manifest, the object uploads to the
publication's key prefix, and serving returns it with the correct media type
— and **the reader affordance is exercised**: a served HTML page of the
PDF-enabled version exposes the working PDF link — closing VG-4 with
evidence.

## Scope

1. Prerequisites: 13 landed; the build environment can install
   `DOCS_PDFPACKAGES` (the workflow's runner is Ubuntu — the packages'
   install path is part of 13's wiring; this plan exercises it).
2. Execute a PDF-enabled publish (workflow dispatch, or the local publisher
   CLI against a disposable deployment — whichever 13's landed shape
   supports; recorded either way). The dispatch/CLI carries an **explicit
   safe, non-reserved `version` input** — never the reserved
   `default`/`stable`/`latest` markers nor the omitted-input default
   ([`scripts/publish.py:64–68`](../scripts/publish.py); see
   [D2](decisions/D2-versioning-schema-and-precedence.md) and
   [34](34-github-actions-publish-validation.md)'s dispatch rule).
3. Verify: the manifest includes the PDF; the PDF object serves with
   `application/pdf`; the HTML tree serves unchanged alongside it; **the
   served HTML page of the PDF-enabled version exposes the working PDF
   link** ([13](13-pdf-publishing-serving-and-reader-affordance.md)'s
   affordance), and a PDF-disabled version shows none.
4. Record results; failures become documented findings with proposed
   follow-ups.

## Non-goals

- Building the PDF wiring itself — [13](13-pdf-publishing-serving-and-reader-affordance.md)
  (hard dependency).
- PDF content/quality review (the object's existence, size, checksum, and
  servability are the validated facts).
- Latency, ingress, or other validation scopes.

## Proposed approach

Execute 13's landed feature once, capture the evidence, and cross-link it back
to 13's acceptance criteria (13's own acceptance anticipates this run).

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 13 — the enable setting, wiring, and affordance it exercises.
- Ordering note: prerequisite 13 completes first; the exercise is
  **state-aware** for the credential model (pre-[08](08-minimal-publish-credential-cutover.md)
  the legacy pair, post-08 the cutover pair — recorded either way), and the
  serve assertions follow the **explicit authorized enablement** once
  [01](01-serving-publication-gating-and-version-enablement.md) has landed
  (D2 rule 1; the recorded run states which applied). No coupled-landing mechanism of any kind exists (the [README](README.md)
  ordering contract).
- Coordination (soft): [34](34-github-actions-publish-validation.md) (a
  workflow-dispatch variant may reuse that plan's disposable deployment).

## Affected components

None (validation task).

## Data model change & development-reset expectation

N/A — no schema change. Published PDF content targets disposable development
storage; cleanup afterward is a manual, documented step.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The exercise publishes to a disposable deployment with the existing
  two-credential gate; no secrets in evidence (masked logs).
- No reader-facing risk: an unpublished PDF is unservable under
  [01](01-serving-publication-gating-and-version-enablement.md)'s membership
  gate.

## Rollback

Tear down the disposable deployment / delete development content (manual,
documented). No repository changes to revert.

## Testing plan

**Ordering note (state-aware):** the validated sequence *is* the test:
PDF-enabled publish → manifest contains the PDF → **explicit authorized
enablement — once [01](01-serving-publication-gating-and-version-enablement.md)
has landed (D2 rule 1; against the pre-01 baseline the publish serves
immediately and the sequence is unaffected as written)** — → object serves
with `application/pdf` → HTML unchanged → the affordance exercised. The
recorded run states which state and credential model applied. No coupled-landing mechanism of any kind exists (the [README](README.md)
ordering contract).

## Acceptance criteria

- [ ] A PDF-enabled publish completed end-to-end with the run recorded —
      **including the explicit authorized enablement step once
      [01](01-serving-publication-gating-and-version-enablement.md) has
      landed** (recorded state: pre-01 baseline serves immediately; post-01
      enables explicitly first).
- [ ] The built PDF is part of the publication's manifest and serves with
      `application/pdf` at its published path.
- [ ] The HTML documentation serves unchanged in the same publication.
- [ ] **The reader affordance is exercised:** a served HTML page of the
      PDF-enabled version exposes the working PDF link (the link fetches
      the PDF with `application/pdf`); a PDF-disabled version shows no
      link.
- [ ] No repository file changed by this validation.

## Validation evidence to attach on execution

Run/publish logs (masked); the manifest entry; served-PDF response headers;
the affordance exercise record (the served page's PDF link fetched); cleanup
note.
