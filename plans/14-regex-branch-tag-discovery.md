# Plan 14 — Regex branch/tag discovery

## Status

Proposed — not implemented.

## Traceability

PB-6, RC-5 (part).

## Background & evidence

- PB-6 (Missing): "No discovery or configurable regex selection appears in the
  supplied docs workflow, publisher version selection, or publication
  metadata" — verified:
  [`.github/workflows/publish-docs.yaml:3–14`](../.github/workflows/publish-docs.yaml)
  (dispatch-only, no ref filtering beyond it),
  [`scripts/publish.py:64–70`](../scripts/publish.py) (`default_version`:
  tag name or `latest`), and no publication metadata carries source-ref
  identity ([`models.py:75–98`](../doc_hosting/registry/models.py)).

## Decision gates

None. ([D2](decisions/D2-versioning-schema-and-precedence.md) is DECIDED —
not implemented: label constraints bind at **enablement** via
[08](08-versioning-schema-and-ordering.md), and the optional source-ref
allow-rule at **acceptance** is [12](12-branch-tag-version-mapping.md)'s.
Both are distinct from this plan's discovery filter, which decides only
which refs *trigger* a publish: a regex match never widens
[13](13-publish-triggers-on-merge-and-tag.md)'s protected-ref boundary, never
bypasses 12's acceptance rule, and never implies enablement.)

## Goal & bounded outcome

Newly pushed branches and tags matching configured regex patterns can publish
documentation automatically (with versions resolved per
[12](12-branch-tag-version-mapping.md)), while every regex match stays
constrained to [13](13-publish-triggers-on-merge-and-tag.md)'s protected-ref
trust boundary. Bounded: the discovery filter extends 13's trigger machinery;
it adds no new authority of its own.

## Proposed approach

Introduce project-configurable regex patterns (branch-pattern set and
tag-pattern set, stored like 12's rules with audited CRUD and a thin admin
adapter) consumed by the publish flow to decide whether a triggering ref is
**selected for a publish attempt** — publishability itself is decided
downstream by 13's protected-ref boundary and 12's optional acceptance
allow-rule. The outer boundary is [13](13-publish-triggers-on-merge-and-tag.md)'s
**protected-ref ruleset** — pattern-capable protection rules, deliberately
*not* a name enumeration, so that this plan's regex can select **newly
created** refs (PB-6's actual requirement) inside that boundary without any
enumeration change. This plan's patterns *further filter within* the
protected boundary — a regex match alone can never widen it. Pattern
semantics (full-match vs. search, anchoring) are an engineering option
settled at review and recorded.

## Authorization & secrets-exposure gate (required format; inherited and
extended from [13](13-publish-triggers-on-merge-and-tag.md))

1. **Eligible-triggering-ref boundary:** unchanged — 13's pattern-capable
   protected-ref ruleset stays the outer boundary; regex matches apply only
   to refs already inside it. Because the boundary matches patterns (not a
   fixed name list), a newly created ref can be inside it (for example, a tag
   matching a protected tag pattern), which is exactly what makes this plan's
   two acceptance criteria jointly satisfiable.
2. **Change control on workflow/build inputs:** regex rules are control-plane
   data with audited mutations, so pattern edits require the same authority as
   12's mapping edits (and 05's enforcement where applicable); workflow-file
   and protection-configuration change control are 13's evidence, still
   required.
3. **Secrets-availability policy:** unchanged from 13 — the publish
   credentials are environment-scoped to the protected boundary, and no
   regex-matched run from a fork or a ref outside the protected boundary ever
   receives **any publish credential** (the deployment bearer token or any
   binding's repo-scoped CI secret — the cutover pair **wired by
   [05](05-project-modification-authorization.md); 13 extends that wiring to
   the automatic triggers**). An unset allow-rule
   ([12](12-branch-tag-version-mapping.md)) never relaxes this scoping.

## Scope

1. Regex rule storage + audited CRUD + admin adapter (mirroring 12's shape).
2. Application: the publish flow (and/or workflow, per the option agreed with
   12/13 reviews) filters triggering refs by the patterns.
3. Semantics decision (anchoring, match type) recorded at review; applied
   identically wherever the filter runs.

## Non-goals

- Trigger machinery itself — 13's.
- Label resolution — 12's (a matched ref's version label still comes from the
  mapping or its recorded fallback).
- Auto-disable of superseded versions — [15](15-superseded-version-auto-disable.md).
- Matching *content* (only ref names are matched).

## Dependencies & coordination

- Hard dependencies: [12](12-branch-tag-version-mapping.md), [13](13-publish-triggers-on-merge-and-tag.md).
  On 13: this plan extends its gate — landing before it would create an
  ungated filter (13 itself lands after
  [05](05-project-modification-authorization.md)'s cutover, so this plan
  inherits the final credential model). On 12: this plan's goal and first
  acceptance criterion require **12's label resolution and its recorded
  source-ref identity**, so it runs after 12 by design. This plan
  deliberately defines **no weaker fallback**: regex-selected refs must
  publish with provenance (resolved label and recorded identity), so the
  dependency is hard and 14 is transitively
  aligned with [D2](decisions/D2-versioning-schema-and-precedence.md)
  (DECIDED) through 12.
- Coordination (soft): [15](15-superseded-version-auto-disable.md)
  (consumes 12's recorded identity and this plan's eligibility).

## Affected components

`doc_hosting/registry/models.py` (rule storage), `doc_hosting/registry/services.py`
(rule CRUD + match function), `doc_hosting/registry/admin.py` (adapter),
`.github/workflows/publish-docs.yaml` (consumes the filter per the agreed
option), `tests/unit/`.

## Data model change & development-reset expectation

Schema change: regex rule rows on fresh state; no backfill proposed or
permitted (no rules exist).

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The regex engine must be the standard library's `re` (no exotic engines;
  catastrophic-backtracking-prone patterns are a review-time lint concern —
  the review records a complexity bound for stored patterns).
- Fail closed: an unmatched or errored match attempt publishes nothing.
- All gate items from 13 apply verbatim (see the gate section above).
- Rule mutations audited; no secrets in rules.

## Rollback

Revert the commits; reset development state per the expectation above. With
the filter removed, 13's protected-ref boundary governs alone again; the
credential scoping is 13's guard and is never weakened by this rollback
(standing rule 1).

## Testing plan

**Rollout execution: after-group.** The trigger-enumeration positive (a
newly created ref publishing end-to-end) and the negatives run after
[13](13-publish-triggers-on-merge-and-tag.md)'s trigger boundary and
[12](12-branch-tag-version-mapping.md)'s mapping/identity recording are
live (post-cutover). Owner of post-group revalidation: none.

- Unit: patterns match intended refs and reject non-matching ones under the
  recorded semantics; CRUD audited.
- **Demonstrated negative test (required):** a regex-matching ref that is
  *outside* 13's protected-ref ruleset publishes nothing and receives no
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
      publishing, with versions resolved per 12 and the source-ref identity
      recorded per 12.
- [ ] A regex-matched publish still passes through 12's acceptance (the
      source-ref allow-rule) and D2's enablement lifecycle — the regex
      governs discovery only, and the matched version starts disabled unless
      D2's approved-stream-succession exception applies.
- [ ] A **newly created** ref matching the protected-boundary pattern and a
      project pattern publishes without any enumeration change (demonstrated
      positive test — PB-6).
- [ ] A regex match alone never publishes: refs must also be inside 13's
      protected-ref ruleset (demonstrated negative test — jointly satisfiable
      with the criterion above because the boundary is pattern-capable).
- [ ] No fork or outside-boundary run receives publish credentials (the
      cutover pair — both asserted).
- [ ] Pattern semantics and complexity bound are recorded; CRUD is audited.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The semantics/complexity decision record; negative and positive workflow run
evidence (including the new-ref positive run); CI link; the coordination note
with 12/13 on where matching runs and where identity is recorded.
