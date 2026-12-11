# Plan 15 — Regex branch/tag discovery

## Status

Proposed — not implemented.

**Plan type:** Engineering. **Lineage:** formerly plan 14 (renumbered and
amended in the updated-requirements replan; the consent boundary is the G3
addition).

## Traceability

**Requirements (updated):** HV-FUNC-1, HV-CONF-3; supports CORE-CONF-4
(discovery selects the refs the update flow connects).

**Register:** A4 (the consent-boundary negative: rules never consent).

**Legacy IDs:** PB-6, RC-5 (part) — historical cross-reference only (the
old assessment basis is a deleted working-tree file; state at git
`133a78f`).

## Background & evidence

- PB-6 (Missing): "No discovery or configurable regex selection appears in
  the supplied docs workflow, publisher version selection, or publication
  metadata" — verified:
  [`.github/workflows/publish-docs.yaml:3–14`](../.github/workflows/publish-docs.yaml)
  (dispatch-only, no ref filtering beyond it),
  [`scripts/publish.py:64–70`](../scripts/publish.py) (`default_version`:
  tag name or `latest`), and no publication metadata carries source-ref
  identity ([`models.py:75–98`](../doc_hosting/registry/models.py) — the
  identity recording landed via [05](05-branch-tag-version-mapping.md)).

## Decision gates

None. ([D2](decisions/D2-versioning-schema-and-precedence.md) is DECIDED —
not implemented, amended per the updated-requirements precedence: label
constraints bind at **enablement** via [04](04-versioning-schema-and-ordering.md),
and the optional source-ref allow-rule at **acceptance** is
[05](05-branch-tag-version-mapping.md)'s. Both are distinct from this plan's
discovery filter, which decides only which refs *trigger* a publish: a regex
match never widens [14](14-publish-triggers-on-merge-and-tag.md)'s
protected-ref boundary, never bypasses 05's acceptance rule, and **never
implies enablement** — the amended rule 2 consent boundary (design gate G3,
proposed): **merely creating a regex rule does not consent** to new-major
auto-publication; a **dedicated per-project automation-approval setting**
(default **off**) opts the project into configured-rule-based stream
approval for new majors — the setting is [16](16-superseded-version-auto-disable.md)'s
consumption; this plan's filter only selects refs for a publish attempt.)

## Goal & bounded outcome

Newly pushed branches and tags matching configured regex patterns can publish
documentation automatically (with versions resolved per
[05](05-branch-tag-version-mapping.md)), while every regex match stays
constrained to [14](14-publish-triggers-on-merge-and-tag.md)'s protected-ref
trust boundary. Bounded: the discovery filter extends 14's trigger machinery;
it adds no new authority of its own — and it **never consents** to
new-major auto-publication (gate G3's consent boundary; the consent setting
is a separate, dedicated control consumed by
[16](16-superseded-version-auto-disable.md)).

## Proposed approach

Introduce project-configurable regex patterns (branch-pattern set and
tag-pattern set, stored like 05's rules with audited CRUD and a thin admin
adapter) consumed by the publish flow to decide whether a triggering ref is
**selected for a publish attempt** — publishability itself is decided
downstream by 14's protected-ref boundary and 05's optional acceptance
allow-rule. The outer boundary is [14](14-publish-triggers-on-merge-and-tag.md)'s
**protected-ref ruleset** — pattern-capable protection rules, deliberately
*not* a name enumeration, so that this plan's regex can select **newly
created** refs (PB-6's actual requirement) inside that boundary without any
enumeration change. This plan's patterns *further filter within* the
protected boundary — a regex match alone can never widen it. Pattern
semantics (full-match vs. search, anchoring) are an engineering option
settled at review and recorded.

## Authorization & secrets-exposure gate (required format; inherited and
extended from [14](14-publish-triggers-on-merge-and-tag.md))

1. **Eligible-triggering-ref boundary:** unchanged — 14's pattern-capable
   protected-ref ruleset stays the outer boundary; regex matches apply only
   to refs already inside it. Because the boundary matches patterns (not a
   fixed name list), a newly created ref can be inside it (for example, a tag
   matching a protected tag pattern), which is exactly what makes this plan's
   two acceptance criteria jointly satisfiable.
2. **Change control on workflow/build inputs:** regex rules are control-plane
   data with audited mutations, so pattern edits require the same authority as
   05's mapping edits (and the tier enforcement where applicable —
   **regex-rule CRUD tier: maintainers of the project + staff via
   [07](07-operation-authorization-enforcement.md)'s operation table (M8;
   enforced inside the service function at this plan's own landing,
   fail-closed when identity cannot be resolved)**); workflow-file and
   protection-configuration change control are 14's evidence, still
   required.
3. **Secrets-availability policy:** unchanged from 14 — the publish
   credentials are environment-scoped to the protected boundary, and no
   regex-matched run from a fork or a ref outside the protected boundary ever
   receives **any publish credential** (the deployment bearer token or any
   binding's repo-scoped CI secret — the cutover pair **wired by
   [08](08-minimal-publish-credential-cutover.md); 14 extends that wiring to
   the automatic triggers**). An unset allow-rule
   ([05](05-branch-tag-version-mapping.md)) never relaxes this scoping.

## Scope

1. Regex rule storage + audited CRUD + admin adapter (mirroring 05's shape)
   with the M8 tier check.
2. Application: the publish flow (and/or workflow, per the option agreed with
   05/14 reviews) filters triggering refs by the patterns.
3. Semantics decision (anchoring, match type) recorded at review; applied
   identically wherever the filter runs.

## Non-goals

- Trigger machinery itself — 14's.
- Label resolution — 05's (a matched ref's version label still comes from the
  mapping or its recorded fallback).
- Auto-disable of superseded versions — [16](16-superseded-version-auto-disable.md).
- **Consent to new-major auto-publication** — the **dedicated per-project
  automation-approval setting** (gate G3, default **off**), whose consumption
  is [16](16-superseded-version-auto-disable.md)'s; this plan's rules select
  refs only.
- Matching *content* (only ref names are matched).

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 05, 14 — label resolution and recorded identity; the trigger boundary its filter extends.
- Ordering note: prerequisites 05/14 complete first; the trigger-enumeration
  positive and negatives run post-cutover (through 14's chain). No coupled-landing mechanism of any kind exists (the
  [README](README.md) ordering contract).
- Coordination (soft): [16](16-superseded-version-auto-disable.md)
  (consumes 05's recorded identity, this plan's eligibility, **and the G3
  consent setting whose selection boundary this plan's rules respect**).

## Affected components

`doc_hosting/registry/models.py` (rule storage), `doc_hosting/registry/services.py`
(rule CRUD + match function + the M8 tier check), `doc_hosting/registry/admin.py`
(adapter), `.github/workflows/publish-docs.yaml` (consumes the filter per the
agreed option), `tests/unit/`.

## Data model change & development-reset expectation

Schema change: regex rule rows on fresh state; no backfill proposed or
permitted (no rules exist).

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The regex engine must be the standard library's `re` (no exotic engines;
  catastrophic-backtracking-prone patterns are a review-time lint concern —
  the review records a complexity bound for stored patterns).
- Fail closed: an unmatched or errored match attempt publishes nothing.
- All gate items from 14 apply verbatim (see the gate section above).
- Rule mutations audited; no secrets in rules.

## Rollback

Revert the commits; reset development state per the expectation above. With
the filter removed, 14's protected-ref boundary governs alone again; the
credential scoping is 14's guard and is never weakened by this rollback
(standing rule 1).

## Testing plan

**Ordering note:** the trigger-enumeration positive (a newly created ref
publishing end-to-end) and the negatives run after
[14](14-publish-triggers-on-merge-and-tag.md)'s trigger boundary and
[05](05-branch-tag-version-mapping.md)'s mapping/identity recording are live
(post-cutover, via the prerequisite chain). No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- Unit: patterns match intended refs and reject non-matching ones under the
  recorded semantics; CRUD audited; a non-maintainer identity is rejected
  fail-closed on rule CRUD (the M8 tier).
- **Consent boundary (required, gate G3):** with the project's
  automation-approval setting **off**, a schema-matching **new major**
  (e.g. `2.0.0` after `1.x`) **starts disabled** even when a configured
  regex rule matches it — creating/editing the rule selects the ref for
  publishing only and never consents to auto-publication (the setting's
  on-case is [16](16-superseded-version-auto-disable.md)'s positive
  acceptance).
- **Demonstrated negative test (required):** a regex-matching ref that is
  *outside* 14's protected-ref ruleset publishes nothing and receives no
  credentials; a ref matching neither the boundary nor the patterns
  publishes nothing.
- **Demonstrated positive test (required for PB-6):** a **newly created** ref
  (for example, a fresh tag) that matches both the protected-boundary
  pattern and a configured project pattern publishes end-to-end **without any
  boundary enumeration change** — this is the acceptance that a name-list
  boundary would make impossible.
- Unit: a malformed/anchoring-edge pattern fails closed (no match ⇒ no
  publish), never errors open.
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] Configured regex patterns select newly pushed matching branches/tags for
      publishing, with versions resolved per 05 and the source-ref identity
      recorded per 05.
- [ ] **The consent boundary holds (gate G3):** with the automation-approval
      setting off, a schema-matching new major starts disabled even when a
      rule matches it — rules select refs only, never consent to
      auto-publication (the setting's on-case is 16's).
- [ ] A regex-matched publish still passes through 05's acceptance (the
      source-ref allow-rule) and D2's enablement lifecycle — the regex
      governs discovery only, and the matched version starts disabled unless
      D2's approved-stream-successor exception (or the G3 consent setting,
      via 16) applies.
- [ ] A **newly created** ref matching the protected-boundary pattern and a
      project pattern publishes without any enumeration change (demonstrated
      positive test — PB-6).
- [ ] A regex match alone never publishes: refs must also be inside 14's
      protected-ref ruleset (demonstrated negative test — jointly satisfiable
      with the criterion above because the boundary is pattern-capable).
- [ ] No fork or outside-boundary run receives publish credentials (the
      cutover pair — both asserted).
- [ ] Pattern semantics and complexity bound are recorded; CRUD is audited
      (maintainers + staff tier, fail-closed for other identities).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The semantics/complexity decision record; negative and positive workflow run
evidence (including the new-ref positive run and the consent-boundary
disabled-new-major run); CI link; the coordination note with 05/14 on where
matching runs and where identity is recorded.
