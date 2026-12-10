# Plan 18 — Transition guide: migrating documentation from Read the Docs

## Status

Proposed — not implemented.

## Traceability

PB-2 (guide half), RC-6 (part).

## Background & evidence

- PB-2 (Partial): "The publishing guide lists the new variables/secrets and
  manual procedure" — verified:
  [`docs/how-to/publish-documentation.rst:4–56`](../docs/how-to/publish-documentation.rst)
  (repository settings table: `DOC_HOSTING_API_URL` variable,
  `DOC_HOSTING_API_TOKEN` and `DOC_HOSTING_PROJECT_SECRET` secrets,
  `DOC_HOSTING_DOMAIN` variable; plus the CLI procedure). "It does not
  provide an existing-project migration walkthrough or map existing Read the
  Docs environment variables to replacements."
- What a downstream project's RTD setup actually reads (verified in this
  repo's own RTD-era configuration, as concrete examples of the vocabulary
  downstream owners use): `READTHEDOCS_CANONICAL_URL` and `READTHEDOCS`
  ([`docs/conf.py:12,15,44–45`](../docs/conf.py)), and the build-environment
  variables Read the Docs injects (e.g., `READTHEDOCS_VERSION_TYPE`,
  `READTHEDOCS_OUTPUT`, `READTHEDOCS_VIRTUALENV_PATH` —
  [`.readthedocs.yaml`](../.readthedocs.yaml)). The guide must map the
  environment variables downstream owners actually rely on, discovered during
  authoring; the list above is a starting inventory, not the full map.
- Audience boundary: **downstream documentation owners** migrating their
  projects to doc-hosting. This repository's *own* RTD deconfiguration is
  [27](27-readthedocs-deconfiguration.md)'s scope, not this guide's.

## Decision gates

None.

## Goal & bounded outcome

A how-to guide in the repository's documentation set that walks an existing
Read the Docs project owner through migrating to this solution: the GitHub
Actions changes, the required repository variables/secrets, and the mapping of
Read the Docs environment variables to their replacements (with explicit
"no replacement exists" entries where true). Bounded: one guide, linked from
the existing publishing how-to; follow-up notes land as
[11](11-pdf-publishing-and-serving.md)/[13](13-publish-triggers-on-merge-and-tag.md)/[16](16-multi-project-repository-publishing.md)/[17](17-custom-build-commands.md)
arrive.

## Scope

1. Diataxis placement: a how-to guide under `docs/how-to/` (goal-oriented,
   task-shaped, prerequisites stated), linked from
   `publish-documentation.rst` and the relevant landing/index pages — it is
   *not* mixed into the reference pages.
2. Content sections (task-ordered): prerequisites (a doc-hosting deployment
   with API URL and publish credentials; a **claimed project root** — noting
   [04](04-claim-authorization-and-approved-paths.md)'s D1 dashboard-claim
   model replaces the claim-by-first-publish flow when it lands), Actions changes
   (workflow adoption from the supplied `publish-docs.yaml` shape, including
   the eligible-ref and secrets posture downstream owners should replicate),
   required variables/secrets (the existing table, referenced not duplicated),
   RTD environment-variable mapping (starting from the inventory above),
   cutover and rollback steps (RTD remains until the new host serves, per the
   owner's own schedule), and verification (URLs serve; versions API lists the
   migrated versions).
3. Follow-up placeholders: where PDF, trigger automation, multi-project, and
   custom-build support change the story, the guide gains short notes as
   those plans land (tracked as their coordination items) — including the
   credential-model change D6 introduces via
   [05](05-project-modification-authorization.md)/[13](13-publish-triggers-on-merge-and-tag.md)
   (repository-scoped CI secrets and authorised-repository bindings: 05 owns
   the manual-wiring cutover, 13 adds only the automatic triggers on top).
   **Documentation ownership and timing boundary:** the **existing**
   credential references in the product docs (the eleven documents
   enumerated in
   [05](05-project-modification-authorization.md)'s documentation scope
   item, including the management pages) are updated **by 05's same-landing
   documentation cutover, never by this plan**; this guide **references**
   those pages (item 2's "referenced not duplicated") and carries no second
   copy of the credential instructions. The guide's own credential content
   follows **05's landing only** — 13 adds trigger guidance, never a
   credential-pair change. **If the guide is already published when 05
   lands, this plan switches its active credential instructions at 05's
   landing** (update to the landed pair, or reference 05's updated pages
   with no stale active instruction remaining); if it does not yet exist,
   the current-state-versus-future-state authoring rule stands until 05,
   and a guide authored after 05 documents the landed pair as current
   behavior.

## Non-goals

- Migrating *this* repository's own RTD configuration — [27](27-readthedocs-deconfiguration.md).
- Server-side changes of any kind.
- An exhaustive catalogue of every RTD feature (the guide covers the
  documented, commonly relied-upon variables and links Read the Docs' own
  reference for the rest).
- Importing any historical content or metadata from RTD (no migration tooling:
  the greenfield baseline applies downstream too — owners re-publish builds).

## Proposed approach

Author the guide against verified current behavior (the workflow, the
publisher, the versions API) with the how-to structure the repository's
documentation set already uses; validate with the repository's documentation
checks (build, spelling, link checking). The guide is deliverable immediately
(it documents today's manual flow) and accrues the follow-up notes listed
above. **The guide describes the desired future state where named** (the D1
dashboard claim, the D6 credential pair) and marks it as such — it never
presents future policy as already-running behavior.

## Dependencies & coordination

- Hard dependencies: none.
- Coordination (soft): [27](27-readthedocs-deconfiguration.md) (this repo's
  RTD config vs. downstream owners' — the guide must not depend on 27's
  outcome; it is written for *their* repositories), and the four follow-up
  plans named in the goal.

## Affected components

`docs/how-to/` (new guide page), the how-to index/landing link,
`docs/redirects.txt`-style navigation only if the repository's tooling
requires an entry (no page moves).

## Data model change & development-reset expectation

N/A — documentation content only.

## Security considerations

- The guide documents secrets by *name and kind* only (matching the existing
  how-to's practice: "Do not reuse the global token as the project secret.
  Never print either value…" — quoted as **today's** credential pair); no real
  credentials in examples, ever. **Credential-transition follow-up (recorded,
  tied to authoring/cutover):** the guide's credential-instruction content
  **switches to D6's model** (deployment bearer token kept + repository-scoped
  CI secret **replacing** the old per-project secret) when
  [05](05-project-modification-authorization.md) lands — at authoring time
  the guide marks the current pair as current-state and carries the
  transition note, so it never teaches the wrong credential pair to
  downstream owners. An already-published guide **never carries the old pair
  as active instruction past 05's landing**, and the D6 pair's
  "future-state" label **ends at 05's landing**; switching the *existing*
  reference/how-to pages is 05's scope (**single owner — no duplicate**);
  [13](13-publish-triggers-on-merge-and-tag.md)'s later landing adds
  trigger-boundary guidance only.
- The Actions-changes section must carry [13](13-publish-triggers-on-merge-and-tag.md)'s
  trust-boundary guidance (eligible refs, secrets never on forks) so
  downstream adopters do not replicate an unsafe trigger posture.

## Rollback

Revert the documentation commit. No product impact.

## Testing plan

**Rollout execution: before-group or after-group — any time.** These checks
never publish
(documentation build + source-of-truth comparison), so the deployment
window does not constrain them. The credential-transition revalidation is
keyed to **[05](05-project-modification-authorization.md)'s landing** (not
"05/13"): at that boundary, source-compare the guide's credential
instructions against the landed pair and 05's updated pages; if the guide
does not exist yet, record that state (nothing to compare) and apply the
authoring rule when it is authored;
[13](13-publish-triggers-on-merge-and-tag.md)'s landing triggers only the
trigger-guidance follow-up — owner: this plan, as a standing-rule-2
revalidation.

- Documentation checks per repository tooling: build with warnings as
  errors, spelling, and link checking (the repo's documentation-checks
  workflow) over the new page and its inbound links.
- Task-walkthrough validation: the guide's Actions/variables steps are checked
  against the current `publish-docs.yaml` and publisher CLI for accuracy
  (every command and setting name matches current behavior — source-of-truth
  comparison, per documentation standards).

## Acceptance criteria

- [ ] The guide exists under `docs/how-to/`, is linked from the publishing
      how-to, and covers Actions changes, required variables/secrets, and an
      RTD environment-variable mapping with explicit no-replacement entries.
- [ ] Every command, setting name, and claim in the guide matches current
      verified behavior (no invented features); named future-state items (D1
      dashboard claim, D6 credential pair) are marked as such **only until
      the named plan lands**, never stated as already-running behavior.
- [ ] **If the guide exists when 05 lands, its credential instructions switch
      at that same landing** (verified by the source comparison); an absent
      guide is out of scope for this criterion until authored.
- [ ] The documentation checks (build/spelling/links) pass with the new page.
- [ ] No secrets or real credentials appear in the guide.
- [ ] `uv run pytest` is green (nothing code-side changed).

## Validation evidence to attach on execution

Docs-check run output (build/spelling/link); the source-of-truth comparison
note; the landing-page link evidence.
