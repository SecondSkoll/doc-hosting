# D1 — Approved paths

## Status

DECIDED — not implemented.

## Context & evidence

The assessment (SC-1) found that "the first holder of the global token can
claim an unclaimed root with their chosen secret; there is no team/repository
approval rule" ([`server.py:210–245`](../../doc_hosting/server.py), gated by
the deployment bearer token, then
[`services.py:202–241`](../../doc_hosting/registry/services.py) `_claim_root`,
which enforces only shadow/nesting rules — no allowlist of claimable roots).
The assessment's *Limitations and Open Questions* records: "Product decisions
are still needed for 'approved paths'." RC-1 asks to define "who may claim a
root."

This record owns that product decision. The mechanism, storage, and enforcement
point for the chosen rule are plan
[`04`](../04-claim-authorization-and-approved-paths.md)'s engineering scope; this
record decides **what counts as approved**.

This record also owns one adjacent namespace-policy sub-decision, recorded via
[`26`](../26-legacy-registry-importer-removal.md)'s coordination: the `_registry`
reserved segment (`paths.py:17`; its original purpose was the legacy registry
JSON prefix, `paths.py:8`) outlives the legacy importer that plan removes —
**whether `_registry` is then dropped from `RESERVED_SEGMENTS` or retained as
harmless defense-in-depth is decided here.** Plan 26 changes nothing about the
reservation and preserves current safety until this record resolves it.

## Owner

Michael P

## Options

Historical assessment-derived options — the selection is recorded by the
markers below and the Resolution. The assessment prescribes no mechanism, so the
decision owner selects among:

1. **Keep the current open-claim model** — any holder of the deployment bearer
   token may claim any unclaimed root. (This is current, verified behavior; the
   assessment documents it as the gap.) **Superseded by the resolution.**
2. **Operator-maintained approval list of claimable roots** — a root may be
   claimed only if an operator has pre-approved it (RC-1's "who may claim a
   root"); representation and maintenance surface are plan 04's to design.
   **Superseded by the resolution.**
3. **Claims gated on the ownership/maintainer model** — claimability follows the
   identity policy resolved by [D6](D6-project-ownership-and-contributor-identity-policy.md)
   (e.g., only designated maintainers may claim). **Chosen.**

## Required output

A written statement of: (a) which of the options above (or which stated
alternative) applies; (b) the rule a claim must satisfy before `_claim_root`
accepts it; (c) how the rule is administered and audited (who may approve, and
that every claim decision is auditable per project conventions); (d) the
`_registry` reserved-segment disposition — dropped from `RESERVED_SEGMENTS`
or retained as defense-in-depth once plan 26's legacy-importer removal has
landed (until then, and until this clause is answered, the reservation stays
exactly as-is).

## Blocks

Original decision dependencies; plan alignment was applied in the
plans-alignment update (see each plan's *Decision gates*).

- [`04`](../04-claim-authorization-and-approved-paths.md) — claim-time
  authorization (original decision dependency; alignment applied).

## Resolution

Approved product decisions; the approved behavior is future policy, not a
description of current implementation.

**(a) Chosen option.** Explicit control-plane claim — record option 3
("claims gated on the ownership/maintainer model"), concretised. Options 1
(open claim) and 2 (operator allowlist) are **superseded by the
resolution**.

**(b) Claim rule.** A root is claimed **only through the dashboard**, by an
authenticated account holding a **staff-authorised creator privilege**.
Claims take **effect immediately** — the privilege is the gate; there is no
per-claim approval. The **creator automatically becomes the project's first
maintainer**. **CI never creates roots**: a publish to an unclaimed root
fails. Claiming confers no rights beyond creator-maintainership of the
claimed project.

**Nested claims (user-confirmed: "Staff approve nested claims").** **Only
deployment staff may claim roots beneath another project's root**; authorised
creators may still claim **independent** roots immediately. This is a
**staff-only claim action** — an explicit, audited dashboard action by a
staff account — **not** a request/approval queue. **The base claim rule of
clause (b) still applies: a nested claim requires *both* staff status *and*
the staff-authorised creator privilege** (staff status never substitutes
for the privilege; no admin bypass is approved). The structural
shadow/nesting/foreign-ancestor constraints are **retained**; the legacy
**possession-based ancestor authorization** (the ancestor's secret accepts
the nested claim) is **superseded** by this rule.

**(c) Administration and audit.** Staff grant and revoke the creator
privilege via an audited control; claims and privilege changes are audited
with actor attribution.

**(d) `_registry` reserved segment: retained** in `RESERVED_SEGMENTS` as
harmless defense-in-depth after plan
[`26`](../26-legacy-registry-importer-removal.md) lands (plan 26 changes
nothing about it). **Approved.**

**Design-adjustment flag (not settled):** plan
[`04`](../04-claim-authorization-and-approved-paths.md)'s approach (a
predicate inside the publish-path `_claim_root`) predates the
dashboard-claim model and must be re-anchored: claims now originate as
authenticated dashboard actions. Whether claim enforcement remains at
`_claim_root` or becomes a separate control-plane operation — and how the
existing bearer-first publish gate relates to the new claim surface — is
plan 04's adjusted design to propose, not a settled point. The existing
shadow/nesting structural rules are unchanged by this record; the
foreign-ancestor **authorization** rule is superseded by the nested-claims
exception above.

### Followups (out of scope for this record's update)

- Plan [`04`](../04-claim-authorization-and-approved-paths.md) design
  adjustment (the flag above) — **completed in the plans-alignment update**
  (plan 04 re-anchored to the dashboard-claim model, including the
  nested-claims exception). This record does not declare plan 04 or any
  other plan unblocked.
- Stale `OPEN`/`blocked-until-resolved` references in
  [`README.md`](../README.md) and
  [`000-traceability-index.md`](../000-traceability-index.md) — **corrected in
  the plans-alignment update.**
