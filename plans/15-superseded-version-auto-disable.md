# Plan 15 — Superseded-version auto-disable

## Status

Proposed — not implemented. Aligned with
[D2](decisions/D2-versioning-schema-and-precedence.md) (DECIDED — not
implemented); bounded by
[D3](decisions/D3-latest-stable-definition.md)'s pin protection (DECIDED —
not implemented).

## Traceability

PB-7, RC-5 (part).

## Background & evidence

- PB-7 (Missing): "There is no version enablement state, branch/tag identity,
  or version-precedence rule to drive this action"
  ([`models.py:75–92`](../doc_hosting/registry/models.py) — verified: no
  enabled flag exists yet (lands via
  [01](01-serving-publication-gating-and-version-enablement.md));
  [`services.py:577–595`](../doc_hosting/registry/services.py) —
  `grouped_versions` has no precedence).

## Decision gates

[D2](decisions/D2-versioning-schema-and-precedence.md) — DECIDED — not
implemented. Its lifecycle (rules 1–8) defines this plan's exact behavior:
the automatic transition exists **only** as approved-stream succession (rule
3): an automation-published higher minor.patch in an approved stream
**auto-enables** and **retires the previous head** — disabled/hidden,
**retained, never deleted** — in the same motion, bounded by
[D3](decisions/D3-latest-stable-definition.md)'s pin protection (a version
holding a set `stable` marker or an independently-set `default` pin **cannot
be made non-public by it**). D3's user-confirmed **target-eligibility rule**
enforces the pinned⇒public invariant at both ends: a pin may only be **set**
on an enabled (public) version (designation rejected otherwise; selection
never enables implicitly), and pin protection then blocks every non-public
transition while designated. Automation can never disable a current head
outside succession (rule 4); a manual head-disable — **including alias
deletion on a stream head** (rule 5) — **suspends the stream's approval**,
and the next patch starts disabled until renewed explicit approval. The first
version of a new major stream requires manual enablement (rule 2).
Equal-rank versions never supersede (rule 7); standalone labels never
cross-supersede (rule 8); re-publishing a lower version never displaces the
head (rule 6).

## Goal & bounded outcome

When a publication for a higher version (per D2's precedence, established via
[12](12-branch-tag-version-mapping.md)'s recorded source-ref identity — its
scope item 4 — and its mapped labels) deploys **in an approved stream**, the
successor auto-enables and the superseded version's publication is
automatically disabled (via [01](01-serving-publication-gating-and-version-enablement.md)'s
reversible flag) instead of serving stale content beside the new one —
**unless a D3 pin protects it**, in which case retirement is deferred and
**catches up at the moment its last pin is removed** (D3). Bounded: one
automatic transition (disable the superseded, enable the successor) with
audit and the same manual re-enable path 01 provides. Nothing is deleted.

## Scope

1. The precedence-driven disable described above, per (project, language)
   scoping question: whether "superseded" compares within a language only or
   across languages is a review-recorded sub-decision derived from D2's
   total-order clause — not pre-chosen here.
2. Audit: every automatic disable records its cause (superseded by version X
   via ref Y) in the event payload (no secrets).
3. **Stream-approval state** (per project and major line): set when a
   stream's first version is manually enabled (D2 rule 2), suspended by a
   manual head-disable or a head-alias deletion (rules 4–5), renewed by
   explicit approval; while suspended, automation-published successors start
   disabled.
4. Interaction with layout/moves: moves preserve membership (01); disabling
   does not interact with move state machines beyond the flag they already
   respect.

## Non-goals

- Deleting superseded publications or their objects (reversible disable only —
  the requirement's word is "disable"; "retained, never deleted").
- Choosing precedence — D2's.
- The enablement flag and its serving gate — [01](01-serving-publication-gating-and-version-enablement.md)'s.
- Ref discovery/mapping — [12](12-branch-tag-version-mapping.md)/[14](14-regex-branch-tag-discovery.md)'s.
- Marker/pin storage — [06](06-default-version-and-root-redirect.md)'s (this
  plan reads pin state; it never writes it).

## Proposed approach

A post-finalize hook in the publish flow (inside `finalize_upload`'s
transaction, or an immediately-following audited step — an engineering option
settled at review; both must be atomic with respect to the finalize) computes,
per D2's precedence and the **source-ref identity 12 records on the
publication** (ref type and ref name — 12's scope item 4), which *other*
publications of the project are superseded by the just-published version, and
disables them through 01's toggle function (so each disable carries the same
audit event type and reversibility as a manual disable). No deletion occurs —
superseded publications stay recoverable (re-enable) by design. The
succession check reads D3's pin state (via
[06](06-default-version-and-root-redirect.md)'s marker storage — **hard
dependency**): a pinned superseded version stays public and its retirement
catches up when its last pin is removed. **Stream-approval state** (per
project and major line) is recorded: set when a stream's first version is
manually enabled (D2 rule 2), suspended by a manual head-disable or a
head-alias deletion (rules 4–5), and renewed by explicit approval — while
suspended, automation-published successors start disabled.

## Dependencies & coordination

- Hard dependencies: [D2](decisions/D2-versioning-schema-and-precedence.md), [01](01-serving-publication-gating-and-version-enablement.md), [06](06-default-version-and-root-redirect.md), [12](12-branch-tag-version-mapping.md), [14](14-regex-branch-tag-discovery.md).
  Plan 12's source-ref identity recording is the input this plan consumes —
  without it there is no branch/tag identity to drive supersession. Plan 06
  supplies D3's pin storage — without it the pin protection bounding rule 3
  cannot be evaluated.
- Coordination (soft): [08](08-versioning-schema-and-ordering.md) (the
  ordering helper is the only precedence implementation — never re-implemented
  here; its alias machinery delivers the head-alias-deletion signal this
  plan's rule-5 suspension consumes).

## Affected components

`doc_hosting/registry/services.py` (post-finalize disable step, reusing 01's
toggle; the stream-approval state transitions), `doc_hosting/registry/models.py`
(**stream-approval state** — per project and major line), `tests/unit/`.

## Data model change & development-reset expectation

Schema change: the **stream-approval state** (per project and major line:
approved / suspended), recorded on fresh state; no backfill proposed or
permitted. It also consumes 01's `Publication.enabled` and **12's
recorded source-ref identity** (see those plans' reset expectations).

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Fail closed: precedence that cannot be computed (unordered pair per D2)
  disables nothing — never guesses a supersession.
- The automatic path uses exactly the audited toggle 05 authorizes for
  maintainers; it gains no privileged bypass.
- No reader-visible stale-content window beyond 01/02's guarantees: the
  disable applies to the publication, orthogonal to 02's atomic switch.

## Rollback

Revert the commits; disabled-by-automation publications re-enable through 01's
manual toggle. The stream-approval state is disposable under the development
reset above. **Guard-retention note (standing rule 1):** the head-protection
and suspension rules are guards against unwanted non-public transitions; a
rollback that removed them while the automation is wired would let
automation disable heads — so once this plan has landed, rollback retains
the guard commits or stops the publish/automation routes first and proves
with the negative tests that a head is still never auto-disabled outside
succession and a suspended stream's successor still starts disabled. The
reset is never the protection. No data implications: nothing is deleted by
this plan in any state.

## Testing plan

**Rollout execution: after-group (the enabled-stream plan lands last).**
Every
successor publish carries [12](12-branch-tag-version-mapping.md)'s recorded
source-ref identity under the cutover pair after the group's verified lift;
no test in this plan asserts a publication inside the deployment window
(none exists there) or any mid-sequence production claim. Owner of
post-group revalidation: none.

- Unit: publishing a higher version **in an approved stream** — carrying
  12's recorded source-ref identity — auto-enables the successor and disables
  the superseded head in the same motion; each disable is audited with its
  cause; a manual re-enable persists (the automation must not re-disable
  without a new, higher publish).
- Unit: a **pinned** superseded version (set `stable` marker or
  independently-set `default` pin) is **not** retired; its retirement
  **catches up** when the last pin is removed (D3).
- Unit (**head-alias deletion suspends approval — this plan's explicit
  transition test**): with [08](08-versioning-schema-and-ordering.md)'s
  alias machinery and [06](06-default-version-and-root-redirect.md)'s marker
  storage landed, deleting the custom alias of a stream's **head** version
  counts as a manual head-disable (D2 rule 5): the stream's approval is
  **suspended**, and the next automation-published patch in that stream
  **starts disabled** until renewed explicit approval. (The pin-protected
  alias-delete *prevention* is 06's landing criterion, not this test's
  subject.)
- Unit: automation never disables a current head outside succession (D2 rule
  4); a manual head-disable — including head-alias deletion (rule 5) —
  suspends the stream's approval and the next automation-published patch
  starts disabled until renewed explicit approval.
- Unit: the first version of a new major stream starts disabled and requires
  manual enablement (rule 2); equal-rank versions (rule 7) and standalone
  labels (rule 8) are never auto-disabled; re-publishing a lower version
  never displaces the head (rule 6).
- Unit: the stream-approval state is **persisted** (approved/suspended
  recorded per project and major line, survives process restarts); a
  suspended stream's automation-published successor starts disabled; renewed
  explicit approval re-arms the stream; the state is reset by the documented
  development-reset expectation above.
- Unit: the scoping sub-decision (language-local vs cross-language — a
  D2-deferred detail, review-recorded here) behaves exactly as recorded at
  review.
- Unit: finalize failure ⇒ no disable side effects (atomicity per the chosen
  variant).
- `uv run pytest tests/unit` green; PostgreSQL CI for the finalize-adjacent
  transaction.

## Acceptance criteria

- [ ] A higher-version publish in an approved stream (with its source-ref
      identity recorded by 12) auto-enables and disables exactly the
      publications D2's precedence marks superseded, each with an audited
      cause — except pin-protected versions, whose retirement defers and
      catches up at last-pin removal (D3).
- [ ] Superseded versions return 404 (through 01's gate) while the new
      version serves; nothing is deleted (retained, recoverable).
- [ ] Uncomparable versions (equal-rank, standalone) are never
      auto-disabled; a current head is never auto-disabled outside
      succession; a manual head-disable suspends the stream's approval until
      renewed explicit approval.
- [ ] **Head-alias deletion transition:** deleting a stream head's custom
      alias suspends the stream's approval, and the next
      automation-published successor in that stream starts disabled until
      renewed explicit approval (explicit transition test above).
- [ ] The stream-approval state is persisted and observable: a suspended
      stream's next automation-published successor starts disabled; renewed
      explicit approval re-arms it; the approval state survives a service
      restart.
- [ ] Manual re-enable works and persists.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

D2's and D3's resolutions (linked); the scoping and placement decision
records; CI run link including the audit-payload assertions.
