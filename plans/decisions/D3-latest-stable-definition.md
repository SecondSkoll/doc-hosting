# D3 — "Latest stable" definition

## Status

DECIDED — not implemented.

## Context & evidence

The assessment (SV-6) found the banner requirement Missing because "there is
neither a default/latest-stable designation nor a banner setting"
([`server.py:154–165,310–337`](../../doc_hosting/server.py) — stored HTML
bytes are served without any banner or designation injection). RC-3 calls for
"default-version and stable-version policy." The assessment's *Limitations*
records: "Product decisions are still needed for … 'latest stable'."

Plan [`10`](../10-non-default-version-banner.md) needs to know, per project,
which version is the stable/default one so that every *other* served version
can carry the banner. This record defines "latest stable" only; the default
*language* for root redirects is [D4](D4-default-language-selection.md), and
the version *label grammar and precedence* is
[D2](D2-versioning-schema-and-precedence.md).

## Owner

Michael P

## Options

Historical assessment-derived options — the selection is recorded by the
markers below and the Resolution.

1. **Operator-designated stable version per project** — a staff/maintainer sets
   which version is stable through an audited control; stable is a policy
   choice, not a computation. **Superseded by the resolution.**
2. **Automatically highest-precedence version** — "stable" is computed from
   [D2](D2-versioning-schema-and-precedence.md)'s precedence function over the
   project's enabled versions. **Superseded by the resolution.**
3. **Movable alias** — a stable *alias* (its own published pointer) that
   maintainers retarget per release. **Chosen.**

## Required output

A written statement of: (a) which option (or stated alternative) defines
"latest stable" per project; (b) how the designation is stored and changed
(with audit, per project conventions); (c) what serving shows when a project
has no stable designation.

## Blocks

Original decision dependencies; plan alignment was applied in the
plans-alignment update (see each plan's *Decision gates*).

- [`10`](../10-non-default-version-banner.md) — non-default-version banner
  with per-project off switch
  (original decision dependency; alignment applied).

## Resolution

Approved product decisions; the approved behavior is future policy, not a
description of current implementation.

**(a) Definition.** "Latest stable" is the **`stable` marker**: a
**maintainer-set designation**, fixed to one version until deliberately
reassigned. Its lifecycle is distinct from custom aliases: `stable` is
**directly reassigned by a maintainer** (a deliberate retarget action) —
the custom-alias add/delete-never-move dance and its
source-goes-non-public side effect **do not apply** to it. Record options 1
(as a field) and 2 are **superseded by the resolution**; option 3's
movable-pointer intent is realised through the marker with direct
reassignment.

**(b) Storage and change.** The designation is stored and changed through
the dashboard, audited per project conventions (mechanism: plans
[`03`](../03-project-ownership-and-maintainer-model.md) and
[`06`](../06-default-version-and-root-redirect.md)).

**(c) Unset `stable`, and protection while set.** With `stable` unset,
`/docs/stable/…` returns **404** (approved). A version holding `stable`
**cannot be made non-public by any means** while designated (protected from
retirement **and** manual disable). When `stable` is removed or reassigned,
the old version **is disabled immediately only if superseded** (catch-up);
otherwise it keeps its public state.

**Target eligibility (user-confirmed: "Require an enabled target").**
`stable` may designate only an **enabled (public)** version: the designation
action is **rejected** while the target is non-public, and selecting
`stable` **never enables** implicitly (setting it cannot bypass any check).
A set `stable` therefore **always has a public target**: `/docs/stable/…`
404s only while `stable` is unset (clause (c) above). The independently-set
`default` pin follows the **same enabled-target rule** (consistent
application of this answer — no separate question needed).

**Pins and protection (shared with `default`).** Protective pins are the
`stable` marker and an **independently-set** `default`; a *derived* default
pins nothing. Any action that would make a pinned version non-public
**fails with a clearly-stated prevention** ("clear or reassign the marker
first"); protection is **silent while untriggered**. When a version's
**last pin is removed** and it has been superseded, retirement **catches
up at that moment** (confirmed). Retirement itself follows the
approved-stream succession rule of
[D2](D2-versioning-schema-and-precedence.md)'s precedence lifecycle — this
protection bounds that rule.

**Serving semantics of markers.** `stable` and `latest` **serve content at
both the marker URL and the version URL** (`/docs/stable/page` and
`/docs/1.5.0/page`) — **they are not redirects**. **Only `default`
redirects**: to the version's declared effective-name URL
(`/docs/1.5.0/page`), where the effective name follows
[D2](D2-versioning-schema-and-precedence.md)'s alias rule. The serving
mechanism behind marker URLs (storage copies vs serving-time resolution) is
an implementation detail.

**`default` marker.** Resolves to an independently-set pin if present, else
`stable` if set and public, else `latest`. **If `default` has no resolvable
public target, the project root and `/docs/default/…` return 404**
(approved).

### Followups (out of scope for this record's update)

- Plan [`10`](../10-non-default-version-banner.md) alignment (the banner
  uses the same designation, per its coordination note); plan
  [`06`](../06-default-version-and-root-redirect.md) wiring of
  root→default — **completed in the plans-alignment update.** This record
  does not declare any plan unblocked.
- Stale `OPEN`/`blocked-until-resolved` references in
  [`README.md`](../README.md) and
  [`000-traceability-index.md`](../000-traceability-index.md) — **corrected in
  the plans-alignment update.**
- Deferred details: marker storage representation.
