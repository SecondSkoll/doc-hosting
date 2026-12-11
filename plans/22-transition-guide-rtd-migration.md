# Plan 22 — Transition guide: migrating documentation from Read the Docs

## Status

Proposed — not implemented.

**Plan type:** Documentation. **Lineage:** formerly plan 18 (renumbered and
amended in the updated-requirements replan; the legacy-redirect procedure
step is the A12 addition).

## Traceability

**Requirements (updated):** CORE-ACC-1 (the transition-steps half),
CORE-CONF-13c (the legacy-redirect class of M7, documented as a procedure).

**Register:** A12 (the legacy-redirect procedure step), A18 (the "easily"
interpretation for the guide's accessibility). **Legacy IDs:** PB-2 (guide
half), RC-6 (part) — historical cross-reference only (the old assessment
basis is a deleted working-tree file; state at git `133a78f`).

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
- CORE-CONF-13c (verbatim, `updated-requirements.md:47`): "Legacy redirects"
  — the outcome is plan-10-creatable: an arbitrary exact/prefix redirect for
  URLs from a previous hosting/URL scheme; the guide documents the procedure.

## Decision gates

None.

## Goal & bounded outcome

A how-to guide in the repository's documentation set that walks an existing
Read the Docs project owner through migrating to this solution: the GitHub
Actions changes, the required repository variables/secrets, the mapping of
Read the Docs environment variables to their replacements (with explicit
"no replacement exists" entries where true), and the **legacy-redirect
procedure step**. Bounded: one guide, linked from the existing publishing
how-to; follow-up notes land as
[13](13-pdf-publishing-serving-and-reader-affordance.md)/[14](14-publish-triggers-on-merge-and-tag.md)/[17](17-multi-project-repository-publishing.md)/[18](18-custom-build-commands.md)
arrive.

## Scope

1. Diataxis placement: a how-to guide under `docs/how-to/` (goal-oriented,
   task-shaped, prerequisites stated), linked from
   `publish-documentation.rst` and the relevant landing/index pages — it is
   *not* mixed into the reference pages.
2. Content sections (task-ordered): prerequisites (a doc-hosting deployment
   with API URL and publish credentials; a **project registered through the
   approval flow** — noting [06](06-project-registration-and-approval-flow.md)'s
   request/approval model and [08](08-minimal-publish-credential-cutover.md)'s
   landed credential pair when they land), Actions changes (workflow
   adoption from the supplied `publish-docs.yaml` shape, including the
   eligible-ref and secrets posture downstream owners should replicate),
   required variables/secrets (the existing table, referenced not
   duplicated), RTD environment-variable mapping (starting from the
   inventory above), the **legacy-redirect procedure step (A12/M7)**, cutover
   and rollback steps (RTD remains until the new host serves, per the
   owner's own schedule), and verification (URLs serve; versions API lists
   the migrated versions).
3. **The legacy-redirect procedure step (A12/M7, documented with its
   capability, actor, and verification):** "add redirects for URLs from the
   previous hosting/URL scheme" — **capability:** the general redirect store
   and the above-version class ([10](10-redirects-above-one-version-maintainer-surface.md)'s
   maintainer surface); **actor:** maintainers of the project (self-service
   through the dashboard surface) or staff; **verification:** fetch an old
   URL → observe the redirect → fetch the new content (each step's outcome
   recorded). The step names the exact maintenance surface the reader uses
   and the observable sequence that proves it.
4. Follow-up placeholders: where PDF, trigger automation, multi-project, and
   custom-build support change the story, the guide gains short notes as
   those plans land (tracked as their coordination items) — including the
   credential-model change D6 introduces via
   [08](08-minimal-publish-credential-cutover.md)/[14](14-publish-triggers-on-merge-and-tag.md)
   (repository-scoped CI secrets and authorised-repository bindings: 08 owns
   the manual-wiring cutover, 14 adds only the automatic triggers on top).
   **Documentation ownership and timing boundary:** the **existing**
   credential references in the product docs (the eleven documents
   enumerated in [08](08-minimal-publish-credential-cutover.md)'s
   documentation scope item, including the management pages) are updated
   **by 08's same-landing documentation cutover, never by this plan**; this
   guide **references** those pages (item 2's "referenced not duplicated")
   and carries no second copy of the credential instructions. The guide's own
   credential content follows **08's landing only** — 14 adds trigger
   guidance, never a credential-pair change. **If the guide is already
   published when 08 lands, this plan switches its active credential
   instructions at 08's landing** (update to the landed pair, or reference
   08's updated pages with no stale active instruction remaining); if it
   does not yet exist, the current-state-versus-future-state authoring rule
   stands until 08, and a guide authored after 08 documents the landed pair
   as current behavior.

## Non-goals

- Migrating *this* repository's own RTD configuration — [40](40-readthedocs-deconfiguration.md).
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
above. **The guide describes the desired future state where named** (the
[06](06-project-registration-and-approval-flow.md) approval flow, the
[08](08-minimal-publish-credential-cutover.md) credential pair) **and marks
it as such** — it never presents future policy as already-running behavior.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** none.
- Ordering note: this plan has no prerequisites (placed by theme where soft
  coordinations are satisfiable); its checks never publish (documentation
  build + source-of-truth comparison). No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).
- Coordination (soft): [40](40-readthedocs-deconfiguration.md) (this repo's
  RTD config vs. downstream owners' — the guide must not depend on 40's
  outcome; it is written for *their* repositories),
  [10](10-redirects-above-one-version-maintainer-surface.md) (the
  legacy-redirect procedure step's capability surface), and the four
  follow-up plans named in the goal.

## Affected components

`docs/how-to/` (new guide page), the how-to index/landing link,
`docs/redirects.txt`-style navigation only if the repository's tooling
requires an entry (no page moves).

## Data model change & development-reset expectation

N/A — documentation content only.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The guide documents secrets by *name and kind* only (matching the existing
  how-to's practice: "Do not reuse the global token as the project secret.
  Never print either value…" — quoted as **today's** credential pair); no real
  credentials in examples, ever. **Credential-transition follow-up (recorded,
  tied to authoring/cutover):** the guide's credential-instruction content
  **switches to D6's model** (deployment bearer token kept + repository-scoped
  CI secret **replacing** the old per-project secret) when
  [08](08-minimal-publish-credential-cutover.md) lands — at authoring time
  the guide marks the current pair as current-state and carries the
  transition note, so it never teaches the wrong credential pair to
  downstream owners. An already-published guide **never carries the old pair
  as active instruction past 08's landing**, and the D6 pair's
  "future-state" label **ends at 08's landing**; switching the *existing*
  reference/how-to pages is 08's scope (**single owner — no duplicate**);
  [14](14-publish-triggers-on-merge-and-tag.md)'s later landing adds
  trigger-boundary guidance only.
- The Actions-changes section must carry [14](14-publish-triggers-on-merge-and-tag.md)'s
  trust-boundary guidance (eligible refs, secrets never on forks) so
  downstream adopters do not replicate an unsafe trigger posture.

## Rollback

Revert the documentation commit. No product impact.

## Testing plan

**Ordering note:** these checks never publish (documentation build +
source-of-truth comparison), so no ordering constraint applies beyond the
contract's filename order. The credential-transition revalidation is keyed
to **[08](08-minimal-publish-credential-cutover.md)'s landing** (not
"08/14"): at that boundary, source-compare the guide's credential
instructions against the landed pair and 08's updated pages; if the guide
does not exist yet, record that state (nothing to compare) and apply the
authoring rule when it is authored; [14](14-publish-triggers-on-merge-and-tag.md)'s
landing triggers only the trigger-guidance follow-up — owner: this plan, as
a standing-rule-2 revalidation.

- Documentation checks per repository tooling: build with warnings as
  errors, spelling, and link checking (the repo's documentation-checks
  workflow) over the new page and its inbound links.
- Task-walkthrough validation: the guide's Actions/variables steps are checked
  against the current `publish-docs.yaml` and publisher CLI for accuracy
  (every command and setting name matches current behavior — source-of-truth
  comparison, per documentation standards).
- **Legacy-redirect step validation:** the documented procedure's
  verification sequence (fetch old URL → observe redirect → fetch new
  content) is checked against the current redirect surface's behavior, with
  the capability and actor statements matching
  [10](10-redirects-above-one-version-maintainer-surface.md)'s landed
  surface at authoring time (state-honest: the step describes the
  maintainer surface only once 10 has landed; until then it is marked as
  future state).

## Acceptance criteria

- [ ] The guide exists under `docs/how-to/`, is linked from the publishing
      how-to and discoverable through the documentation index (the
      "easily" reading for CORE-ACC-1's accessibility half — A18), and
      covers Actions changes, required variables/secrets, an RTD
      environment-variable mapping with explicit no-replacement entries,
      and the **legacy-redirect procedure step** (capability =
      [10](10-redirects-above-one-version-maintainer-surface.md)'s store;
      actor = maintainers; verification = fetch old URL → observe redirect
      → new content).
- [ ] Every command, setting name, and claim in the guide matches current
      verified behavior (no invented features); named future-state items
      ([06](06-project-registration-and-approval-flow.md)'s approval flow,
      [08](08-minimal-publish-credential-cutover.md)'s credential pair) are
      marked as such **only until the named plan lands**, never stated as
      already-running behavior.
- [ ] **If the guide exists when 08 lands, its credential instructions switch
      at that same landing** (verified by the source comparison); an absent
      guide is out of scope for this criterion until authored.
- [ ] The documentation checks (build/spelling/links) pass with the new page.
- [ ] No secrets or real credentials appear in the guide.
- [ ] `uv run pytest` is green (nothing code-side changed).

## Validation evidence to attach on execution

Docs-check run output (build/spelling/link); the source-of-truth comparison
note; the legacy-redirect step's verification record; the landing-page link
evidence.
