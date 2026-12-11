# D1 — Approved paths

## Status

DECIDED — not implemented.

**Revision banner (§4.3):** Revision proposed per the updated-requirements
precedence — pending owner approval. The amendments below re-decide the
clauses that conflicted with `updated-requirements.md` (CORE-CONF-2's
admin-approval requirement); owner ratification gates **execution** of the
dependent plans (06, 08), never their drafting or sequencing.
**Register:** A1 (the approval-vs-claim conflict this amendment resolves).

## Context & evidence

The old assessment (SC-1) found that "the first holder of the global token
can claim an unclaimed root with their chosen secret; there is no
team/repository approval rule" ([`server.py:210–245`](../../doc_hosting/server.py),
gated by the deployment bearer token, then
[`services.py:202–241`](../../doc_hosting/registry/services.py) `_claim_root`,
which enforces only shadow/nesting rules — no allowlist of claimable
roots). The old assessment's *Limitations and Open Questions* records:
"Product decisions are still needed for 'approved paths'." RC-1 asks to
define "who may claim a root."

This record owns that product decision. The mechanism, storage, and
enforcement point are plans
[06](../06-project-registration-and-approval-flow.md) (machinery) and
[08](../08-minimal-publish-credential-cutover.md) (enforcement)'s engineering
scope; this record decides **what counts as approved**.

**The requirements conflict this amendment resolves (recorded):**
CORE-CONF-2 (verbatim, `updated-requirements.md:33`): "An admin must approve
a new project and the path on which it is served" — the originally-decided
immediate-claim model (privilege-gated, no per-claim approval) contradicted
it; per the updated-requirements precedence, the requirement wins and the
record is amended requirement-conforming.

This record also owns one adjacent namespace-policy sub-decision, recorded
via [39](../39-legacy-registry-importer-stack-removal.md)'s coordination: the
`_registry` reserved segment (`paths.py:17`; its original purpose was the
legacy registry JSON prefix, `paths.py:8`) outlives the legacy importer that
plan removes — **whether `_registry` is then dropped from `RESERVED_SEGMENTS`
or retained as harmless defense-in-depth is decided here.** Plan 39 changes
nothing about the reservation and preserves current safety until this record
resolves it.

## Owner

Michael P

## Options

Historical assessment-derived options — the selection is recorded by the
markers below and the Resolution. The assessment prescribes no mechanism, so
the decision owner selects among:

1. **Keep the current open-claim model** — any holder of the deployment
   bearer token may claim any unclaimed root. (This is current, verified
   behavior; the assessment documents it as the gap.) **Superseded by the
   resolution.**
2. **Operator-maintained approval list of claimable roots** — a root may be
   claimed only if an operator has pre-approved it (RC-1's "who may claim a
   root"); representation and maintenance surface are the plans' to design.
   **Superseded by the resolution.**
3. **Claims gated on the ownership/maintainer model** — claimability follows
   the identity policy resolved by [D6](D6-project-ownership-and-contributor-identity-policy.md).
   **Superseded by the amended resolution** (originally Chosen as the
   immediate-claim concretisation; the updated-requirements precedence
   replaces it with the request/approval flow below).

## Required output

A written statement of: (a) which of the options above (or which stated
alternative) applies; (b) the rule a project registration must satisfy
before it creates a project; (c) how the rule is administered and audited
(who may approve, and that every decision is auditable per project
conventions); (d) the `_registry` reserved-segment disposition — dropped
from `RESERVED_SEGMENTS` or retained as defense-in-depth once plan 39's
legacy-importer removal has landed (until then, and until this clause is
answered, the reservation stays exactly as-is).

## Blocks

Original decision dependencies; the updated-requirements replan re-pointed
them per the amendment (see each plan's *Decision gates*).

- [06](../06-project-registration-and-approval-flow.md) — the registration
  request/approval machinery (original decision dependency; re-anchored).
- [08](../08-minimal-publish-credential-cutover.md) — the publish-path
  enforcement of the approval guarantee (added by the amendment; the old
  plan-04 dependency was decomposed into 06/08).

## Resolution

Approved product decisions; the approved behavior is future policy, not a
description of current implementation.

**(a) Chosen option.** Explicit control-plane **registration with admin
approval** (the amended resolution of the originally-chosen option 3):
CORE-CONF-2's mandatory outcome — an admin must approve the project and the
path — replaces the immediate-claim model. Options 1 (open claim), 2
(operator allowlist), and 3-as-originally-resolved are **superseded by the
amended resolution**.

**(b) Registration rule (amended per M1).** Project registration is a
**dashboard request/approval flow**: an **authenticated maintainer submits
a registration request** (root path, optional domain, repository intent);
**an admin (staff) approves the project and the path**; approval creates
the project **and the requester's first-maintainer membership** in **one
audited transaction** (the membership model is
[D6](D6-project-ownership-and-contributor-identity-policy.md)'s, landed via
plan [03](../03-project-ownership-and-maintainer-model.md)). **Rejection is
recorded with its reason.** The structural shadow/nesting/foreign-ancestor
constraints **evaluate at approval** (a request that would conflict is
rejected with its reason). **Nested requests remain a staff-only action**
(user-confirmed: "Staff approve nested claims" — a request for a root
beneath another project's root is submitted and approved only by staff; no
membership prerequisite, no new role, no admin bypass). **The
creator-privilege concept is superseded by the approval flow** (recorded:
the originally-decided staff-authorised creator privilege and its
immediate-effect claim model no longer exist in this record's policy).

**Enforcement boundary (stated exactly, per the amendment):** the approval
flow's machinery lands first as a **preparatory capability that changes no
pre-existing publish behavior**
([06](../06-project-registration-and-approval-flow.md)): publishing is
untouched for every pre-existing root, and **the legacy claim route
(claim-by-first-publish under the legacy credential pair) remains the
current verified behavior**. Per the adversarial review's finding 1, the
approval-created rows are born **unadoptable** (06's guard: the legacy
authentication paths reject them with a distinct 403), closing the would-be
takeover window between 06 and 08 — an approval-created root is publishable
only after the cutover, under the new pair.
**Denial of unapproved publish roots takes effect only at
[08](../08-minimal-publish-credential-cutover.md)'s cutover:** there,
claim-by-first-publish is removed, **CI never creates roots**, and a
publish to an unclaimed/unapproved root **fails** (pending, rejected, or
never-requested — each at route and service level, audited). **This record
names the transitional state and never presents the approval guarantee as
live before plan 08.**

**(c) Administration and audit.** Approval and rejection are **audited with
actor attribution**; the registration-request surface's administration (the
staff approval action) is likewise audited per project conventions. Staff
retain global admin/recovery override.

**(d) `_registry` reserved segment: retained** in `RESERVED_SEGMENTS` as
harmless defense-in-depth after [39](../39-legacy-registry-importer-stack-removal.md)
lands (plan 39 changes nothing about it). **Approved.**

**Design-adjustment flag (re-anchored by the replan):** the originally
recorded flag — **old plan 04**'s publish-path predicate predating the
dashboard-claim model — is **resolved**: the updated-requirements replan
decomposed the re-anchoring into
[06](../06-project-registration-and-approval-flow.md) (the inert
request/approval machinery) and
[08](../08-minimal-publish-credential-cutover.md) (the publish-path
enforcement). The existing shadow/nesting structural rules are unchanged;
the legacy possession-based foreign-ancestor **authorization** is superseded
by the staff-only nested-request rule above (its removal lands with 08).

### Followups (out of scope for this record's update)

- Plans [06](../06-project-registration-and-approval-flow.md)/[08](../08-minimal-publish-credential-cutover.md)
  alignment — **performed by the updated-requirements replan** (each plan's
  *Decision gates* consume this record as amended). This record does not
  declare either plan unblocked.
- Owner ratification of this amendment (the §4.3 banner) gates execution of
  the dependent plans — never their drafting or sequencing.
