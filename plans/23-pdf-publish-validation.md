# Plan 23 — PDF publish validation (VG-4)

## Status

Proposed — not implemented.

## Traceability

VG-4.

## Background & evidence

- VG-4: the assessment's Limitations note "I did not run … a PDF publish."
  Verified context: the repository's PDF build path exists
  ([`docs/Makefile:163–179`](../docs/Makefile) — `pdf-prep` installs
  `DOCS_PDFPACKAGES`, `pdf` runs latexpdf and relocates the artifacts), but
  the supplied workflow never builds PDFs
  ([`.github/workflows/publish-docs.yaml:33–56`](../.github/workflows/publish-docs.yaml)
  is dirhtml-only). The assessment records no PDF-publish validation; this
  does not establish whether anyone has published a PDF by another route.

## Decision gates

None.

## Goal & bounded outcome

A recorded end-to-end PDF publication: with
[11](11-pdf-publishing-and-serving.md)'s enable setting, a publish run
includes a built PDF in its manifest, the object uploads to the publication's
key prefix, and serving returns it with the correct media type — closing VG-4
with evidence.

## Scope

1. Prerequisites: 11 landed; the build environment can install
   `DOCS_PDFPACKAGES` (the workflow's runner is Ubuntu — the packages'
   install path is part of 11's wiring; this plan exercises it).
2. Execute a PDF-enabled publish (workflow dispatch, or the local publisher
   CLI against a disposable deployment — whichever 11's landed shape
   supports; recorded either way). The dispatch/CLI carries an **explicit
   safe, non-reserved `version` input** — never the reserved
   `default`/`stable`/`latest` markers nor the omitted-input default
   ([`scripts/publish.py:64–68`](../scripts/publish.py); see
   [D2](decisions/D2-versioning-schema-and-precedence.md) and
   [22](22-github-actions-publish-validation.md)'s dispatch rule).
3. Verify: the manifest includes the PDF; the PDF object serves with
   `application/pdf`; the HTML tree serves unchanged alongside it.
4. Record results; failures become documented findings with proposed
   follow-ups.

## Non-goals

- Building the PDF wiring itself — [11](11-pdf-publishing-and-serving.md)
  (hard dependency).
- PDF content/quality review (the object's existence, size, checksum, and
  servability are the validated facts).
- Latency, ingress, or other validation scopes.

## Proposed approach

Execute 11's landed feature once, capture the evidence, and cross-link it back
to 11's acceptance criteria (11's own acceptance anticipates this run).

## Dependencies & coordination

- Hard dependencies: [11](11-pdf-publishing-and-serving.md).
- Coordination (soft): [22](22-github-actions-publish-validation.md) (a
  workflow-dispatch variant may reuse that plan's disposable deployment).

## Affected components

None (validation task).

## Data model change & development-reset expectation

N/A — no schema change. Published PDF content targets disposable development
storage; cleanup afterward is a manual, documented step.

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

**Rollout execution: before-group or after-group (a PDF-enabled publish
publishes — never inside the `{04, 05}` deployment window; the
[README](README.md) rollout contract).** The validated sequence *is* the
test: PDF-enabled publish → manifest contains the PDF → **explicit
authorized enablement — once
[01](01-serving-publication-gating-and-version-enablement.md) has landed
(D2 rule 1: a fresh publish starts disabled; against the pre-01 baseline the
publish serves immediately and the sequence is unaffected as written) —**
→ object serves with `application/pdf` → HTML unchanged. The recorded run
states which state applied.

## Acceptance criteria

- [ ] A PDF-enabled publish completed end-to-end with the run recorded —
      **including the explicit authorized enablement step once
      [01](01-serving-publication-gating-and-version-enablement.md) has
      landed** (recorded state: pre-01 baseline serves immediately; post-01
      enables explicitly first).
- [ ] The built PDF is part of the publication's manifest and serves with
      `application/pdf` at its published path.
- [ ] The HTML documentation serves unchanged in the same publication.
- [ ] No repository file changed by this validation.

## Validation evidence to attach on execution

Run/publish logs (masked); the manifest entry; served-PDF response headers;
cleanup note.
