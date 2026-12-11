# D3 — "Latest stable" definition

## Status

DECIDED — not implemented.

**Revision banner (§4.3):** Revision proposed per the updated-requirements
precedence — pending owner approval. The amendments below re-decide the
clauses that conflicted with `updated-requirements.md` (HV-CONF-1a's marker
redirect; CORE-FUNC-5's unconditional automatic default); owner
ratification gates **execution** of the dependent plans (09, 12), never
their drafting or sequencing.
**Register:** A2 (marker redirect), A16 (the total automatic default).

## Context & evidence

The old assessment (SV-6) found the banner requirement Missing because "there
is neither a default/latest-stable designation nor a banner setting"
([`server.py:154–165,310–337`](../../doc_hosting/server.py) — stored HTML
bytes are served without any banner or designation injection). RC-3 calls for
"default-version and stable-version policy."

Plan [12](../12-non-default-version-banner.md) needs to know, per project,
which version is the stable/default one so that every *other* served version
can carry the banner. This record defines "latest stable" only; the default
*language* for root redirects is [D4](D4-default-language-selection.md), and
the version *label grammar and precedence* is
[D2](D2-versioning-schema-and-precedence.md).

**The requirements conflicts this amendment resolves (recorded):**
HV-CONF-1a (verbatim, `updated-requirements.md:96`): "The system redirects
latest / stable versions to the version selected" — the originally-decided
serve-at-marker-URL semantics ("they are not redirects") contradicted it;
per the updated-requirements precedence, the requirement wins and the
record is amended requirement-conforming. CORE-FUNC-5 (`:24`): "The system
sets an automatic "default" version if none is configured by a maintainer"
— the unconditional automatic default; the originally-decided
404-when-unresolvable clause contradicted it for the standalone-only and
multi-standalone classes; the amendment below makes the default total over
every nonempty public set.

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

Original decision dependencies; the updated-requirements replan renumbered
them per the amendment (see each plan's *Decision gates*).

- [12](../12-non-default-version-banner.md) — non-default-version banner
  with per-project off switch (original decision dependency; renumbered
  from old plan 10).
- Additionally consumed via the amended marker/`default` clauses by
  [09](../09-default-version-marker-redirects-and-root-redirect.md)
  (marker storage and the `default` chain) and, via pin protection, by
  [01](../01-serving-publication-gating-and-version-enablement.md)/[16](../16-superseded-version-auto-disable.md).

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
[03](../03-project-ownership-and-maintainer-model.md) and
[09](../09-default-version-marker-redirects-and-root-redirect.md)).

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
`default` pin and — per [D2](D2-versioning-schema-and-precedence.md) as
amended — the **`latest` pin** follow the **same enabled-target rule**
(consistent application of this answer — no separate question needed).

**Pins and protection (shared with `default` and `latest`).** Protective
pins are the `stable` marker, the `latest` marker, and an
**independently-set** `default`; a *derived* default pins nothing. Any
action that would make a pinned version non-public **fails with a
clearly-stated prevention** ("clear or reassign the marker first");
protection is **silent while untriggered**. When a version's **last pin is
removed** and it has been superseded, retirement **catches up at that
moment** (confirmed). Retirement itself follows the approved-stream
succession rule of [D2](D2-versioning-schema-and-precedence.md)'s precedence
lifecycle — this protection bounds that rule.

**Serving semantics of markers (superseded per M3 — HV-CONF-1a).**
**Amended:** `stable` and `latest` marker URLs **redirect (30x; status
class per design gate G4 — proposed 307, matching the existing
default-redirect shape) to the selected version's effective-name URL**
(`/docs/1.5.0/page`, where the effective name follows
[D2](D2-versioning-schema-and-precedence.md)'s alias rule); `default`
continues to redirect. The target then flows through
[01](../01-serving-publication-gating-and-version-enablement.md)'s
membership gate like any version URL. **Historical annotation (superseded,
retained for the record only):** the prior resolution held that `stable`
and `latest` serve content at both the marker URL and the version URL
("they are not redirects. Only `default` redirects") — that behavior is
**superseded**; [09](../09-default-version-marker-redirects-and-root-redirect.md)'s
tests assert the redirect, never a 200-at-marker. The serving mechanism
behind marker redirects (storage copies vs serving-time resolution) remains
an implementation detail.

**`default` marker (amended — total and deterministic; gate G2
resolved-conforming).** Resolves to the derived chain: an independently-set
pin if present, else `stable` if set and public, else `latest` (the pin, if
set; else computed per
[D2](D2-versioning-schema-and-precedence.md)'s amended `latest` clause —
gate G1's proposed fallback), else the **computed numeric `latest`**
(highest public numeric release, when any public numeric release exists),
else the **standalone fallback (G2): the lexicographically (bytewise)
smallest effective name among the project's public versions** — consumed
from [04](../04-versioning-schema-and-ordering.md)'s single total
standalone-ordering helper, never a second implementation. **404 only when
the project has zero public versions.** The chain is **total over every
nonempty public set**: pins are unique; the numeric order is total in a
valid state (D2 rule 7 keeps equal-rank pairs from joint enablement);
effective names are unique per project (D2's collision rules), so the
bytewise fallback has no ties and covers the multiple-public-standalone
case (`main`, `develop`, …) exactly as it covers a sole standalone version.
**No recency/newest assumption is used anywhere.** A 404-with-public-versions
outcome would require an explicit owner-approved requirements exception;
**none is approved**. **Historical annotation (superseded, retained for the
record only):** the prior resolution held that "if `default` has no
resolvable public target, the project root and `/docs/default/…` return 404
(approved)" — the unqualified 404 is **superseded** by the total chain; the
404 survives only for the zero-public-versions state.

### Followups (out of scope for this record's update)

- Plans [12](../12-non-default-version-banner.md) and
  [09](../09-default-version-marker-redirects-and-root-redirect.md) wiring
  of marker→redirect and root→default — **performed by the
  updated-requirements replan** (each plan's *Decision gates* consume this
  record as amended). This record does not declare any plan unblocked.
- Owner ratification of this amendment (the §4.3 banner) gates execution of
  the dependent plans — never their drafting or sequencing.
- Deferred details: marker storage representation.
