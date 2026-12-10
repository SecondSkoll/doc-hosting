# D2 — Versioning schema and precedence

## Status

DECIDED — not implemented.

## Context & evidence

The assessment (SV-5) found versioning "Missing": "Versions are accepted and
stored as URL-safe labels; the layout flags control whether a version appears
in the URL, not a configurable schema, ordering, or selection rule"
([`models.py:34–49,75–92`](../../doc_hosting/registry/models.py),
[`publish.py:64–68`](../../scripts/publish.py)). PB-7 adds that "there is no
version enablement state, branch/tag identity, or version-precedence rule to
drive" automatic disabling
([`models.py:75–92`](../../doc_hosting/registry/models.py),
[`services.py:577–595`](../../doc_hosting/registry/services.py) `grouped_versions`,
which groups but never orders by precedence). The assessment's *Limitations*
records: "Product decisions are still needed for … the versioning schema and
precedence rules."

Three plans need this single, consistent answer: the metadata/ordering plan
[`08`](../08-versioning-schema-and-ordering.md), the branch/tag mapping plan
[`12`](../12-branch-tag-version-mapping.md), and the auto-disable plan
[`15`](../15-superseded-version-auto-disable.md).

## Owner

Michael P

## Options

Historical assessment-derived options — the selection is recorded by the
markers below and the Resolution. The assessment names no specific schema, so
the decision owner selects among (or states another):

1. **Constrain version labels to a defined grammar** and derive ordering from
   it. The grammar itself is the owner's choice (e.g., a semantic-versioning
   grammar, a calendar-versioning grammar, or a tagged-release-only rule); this
   record must name it. **Superseded by the resolution.**
2. **Keep free-form URL-safe labels, add explicit ordering metadata** — order
   comes from a recorded ordering field (e.g., publish order or an
   operator-assigned rank), not from parsing the label.
   **Superseded by the resolution.**
3. **Hybrid** — free-form labels allowed, with a precedence hint per version
   where parsing fails. **Superseded by the resolution.**

Whatever the choice, the output must define behavior for non-conforming
labels (reject at publish time, or treat as unordered).

## Required output

A written statement of: (a) the label grammar or acceptance rule; (b) the
precedence function that orders any two versions of a project (total order, or
the defined handling of unordered pairs); (c) whether non-conforming labels are
rejected at publish (`begin_upload`) or admitted unordered; (d) that the same
function is the single source used by plans 08, 12, and 15.

## Blocks

Original decision dependencies; plan alignment was applied in the
plans-alignment update (see each plan's *Decision gates*).

- [`08`](../08-versioning-schema-and-ordering.md) — versioning-schema metadata
  and ordering (original decision dependency; alignment applied).
- [`12`](../12-branch-tag-version-mapping.md) — branch/tag → version mapping
  (original decision dependency; alignment applied).
- [`15`](../15-superseded-version-auto-disable.md) — superseded-version
  auto-disable (original decision dependency; alignment applied).

## Resolution

Approved product decisions; the approved behavior is future policy, not a
description of current implementation.

**(a) Acceptance and grammar.** A publish from any branch or tag source ref
is accepted at publish, **subject to the project's optional source-ref
allow-rule** (regex grammar deliberately unspecified — a plan
[`12`](../12-branch-tag-version-mapping.md) detail; the rule applies at
acceptance only, independent of visibility/enablement; unset = nothing is
blocked at acceptance). The default version name is the **source constant**:
the branch or tag name stored **verbatim** at first publish (retained
exactly). **Numeric release grammar: exactly three numeric parts, with an
optional leading `v`.** Two-part labels (`1.4`) and prerelease-style labels
(`1.4.0-rc1`) are **standalone labels**. An **unsafe source name** (e.g. one
containing `/`) has no servable URL: the version is stored but **cannot be
enabled until given a safe custom alias**; a source named exactly `default`,
`stable`, or `latest` likewise **requires another alias** (those markers are
reserved). **Effective-name rule:** an alias, when present, fully replaces
the source constant for parsing and classification — in both directions
(`main` aliased to `1.5.0` joins stream 1; `1.4.2` aliased to `main` leaves
it).

**(b) Precedence and enablement lifecycle (complete):**

1. **Every newly created version starts disabled** (not public); enabling is
   an explicit maintainer/staff action. **Single exception: rule 3**
   (approved-stream successors).
2. The **first version of a new major stream** requires manual enablement.
3. **Stream-approval inheritance (the exception to rule 1):** once a major
   stream has an enabled version, an automation-published **higher
   minor.patch auto-enables (becomes public)** and **retires the previous
   head** — disabled/hidden, **retained, never deleted** — in the same
   motion. This retirement is bounded by
   [D3](D3-latest-stable-definition.md)'s pin protection: a version holding
   a set `stable` marker or an independently-set `default` pin cannot be
   made non-public by it.
4. **Head protection:** disabling the current highest minor.patch of a major
   stream is **manual-only** (automation can never disable a head). A manual
   head-disable **suspends the stream's approval**: the next patch starts
   disabled until renewed explicit approval.
5. **Alias deletion on a stream head counts as a manual head-disable**,
   suspension included. Adding an alias to a disabled version changes
   nothing until it becomes public.
6. **No rollback by re-publish:** ordering is numeric, not publish order;
   re-publishing a lower version never displaces the head.
7. **Equal-rank separate versions:** `1.4.2` and `v1.4.2` are separate
   versions, equal numeric precedence, no mutual supersede — **but one
   schema per major line**: a publish introducing the second schema is
   **stored but blocked from enablement** until a maintainer resolves the
   line to a single schema (resolution uses existing manual disables; **no
   data-deletion capability is promised or implied**). The `latest`
   tie-break "**most recently enabled**" is recorded but **unreachable in a
   valid state**.
8. **Standalone labels:** enable once per label; same-label re-publish
   updates in place without resetting enable state; **manual disable is
   sticky**; **no cross-supersede** with anything.

**(c) Non-conforming labels:** admitted, never rejected at publish;
constrained only by the enablement rules.

**Markers and aliases.** The reserved markers `default`, `stable`, and
`latest` never parse as numeric. `latest` = the **highest public numeric
release** (prereleases and standalone labels are ineligible). **Custom
aliases:** one per version; unique per project across sources; the alias
**replaces** the constant in the serving URL (the original constant URL
**stops serving** while aliased); aliases are **added or deleted, never
moved** — moving = delete from source A (source A **automatically becomes
non-public**) + create on source B (**does not enable B**); alias visibility
**inherits the target's**. Adding a **numeric alias to an already-public**
version requires **showing affected releases and explicit confirmation**
before the effects apply. **Collisions apply to serving names:** assigning
an alias colliding with an existing serving name or constant is
**rejected**; a publish whose constant collides with an existing serving
alias is **stored non-public pending resolution** (the version awaits
collision resolution). The precise scoping of "serving name" (e.g. constants
currently hidden behind aliases) is an implementation design detail — not
decided here.

**(d) Single source.** Confirmed: this precedence function is the single
source used by plans [`08`](../08-versioning-schema-and-ordering.md),
[`12`](../12-branch-tag-version-mapping.md), and
[`15`](../15-superseded-version-auto-disable.md).

### Followups (out of scope for this record's update)

- Plans [`08`](../08-versioning-schema-and-ordering.md),
  [`12`](../12-branch-tag-version-mapping.md),
  [`15`](../15-superseded-version-auto-disable.md),
  [`14`](../14-regex-branch-tag-discovery.md), and
  [`10`](../10-non-default-version-banner.md) alignment — **completed in the
  plans-alignment update.** This record does not declare any plan unblocked.
- Stale `OPEN`/`blocked-until-resolved` references in
  [`README.md`](../README.md) and
  [`000-traceability-index.md`](../000-traceability-index.md) — **corrected in
  the plans-alignment update.**
- Deferred details: plan-15 language scoping of supersede;
  standalone-label display ordering (plan 08); alias storage; confirmation
  UX; "serving name" collision scoping (plans 08/12).
