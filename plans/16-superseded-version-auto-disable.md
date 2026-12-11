# Plan 16 — Superseded-version auto-disable

## Status

Proposed — not implemented. Aligned with
[D2](decisions/D2-versioning-schema-and-precedence.md) (DECIDED — not
implemented, amended per the updated-requirements precedence — revision
pending owner approval); bounded by
[D3](decisions/D3-latest-stable-definition.md)'s pin protection (DECIDED —
not implemented, amended per the updated-requirements precedence).

**Plan type:** Engineering. **Lineage:** formerly plan 15 (renumbered and
amended in the updated-requirements replan; the configurability settings are
the M6/G3 additions).

## Traceability

**Requirements (updated):** HV-FUNC-2, HV-CONF-3 (the G3-consented
auto-serving of schema-matching new tags), HV-CONF-3a/3a1, CORE-CONF-5
(the approved-stream auto-enable exception to the explicit-enable rule);
supports CORE-FUNC-4 (the in-stream successor update), CORE-CONF-13a (the
disable→successor transition), CORE-REL-2 (superseded versions retained
and recoverable), CORE-PERF-3 (the timed in-stream step).

**Register:** A9 (the automation-retirement configurability), A4 (the G3
consent positive). **Legacy IDs:** PB-7, RC-5 (part) — historical
cross-reference only (the old assessment basis is a deleted working-tree
file; state at git `133a78f`).

## Background & evidence

- PB-7 (Missing): "There is no version enablement state, branch/tag identity,
  or version-precedence rule to drive this action"
  ([`models.py:75–92`](../doc_hosting/registry/models.py) — verified: no
  enabled flag exists yet (lands via
  [01](01-serving-publication-gating-and-version-enablement.md));
  [`services.py:577–595`](../doc_hosting/registry/services.py) —
  `grouped_versions` has no precedence).
- HV-FUNC-2 (verbatim, `updated-requirements.md:89`): "Automation **can be
  set to** disable a branch of tag if a higher version is deployed by the
  above" — the decided behavior exists (D2 rule 3) but the "can be set to"
  configurability had no planned artifact until this plan's
  **automation-retirement setting (M6)**.
- HV-CONF-3a (verbatim, `:100`): "A maintainer **can configure** automated
  removal of older tags that have been superseded" — same configurability
  gap, closed by the same setting.

## Decision gates

[D2](decisions/D2-versioning-schema-and-precedence.md) — DECIDED — not
implemented, **amended per the updated-requirements precedence** (revision
pending owner approval). Its lifecycle (rules 1–8) defines this plan's exact
behavior: the automatic transition exists **only** as approved-stream
succession (rule 3): an automation-published higher minor.patch in an
approved stream **auto-enables** and **retires the previous head** —
disabled/hidden, **retained, never deleted** — in the same motion, bounded
by [D3](decisions/D3-latest-stable-definition.md)'s pin protection (a version
holding a set `stable`/`latest` marker or an independently-set `default` pin
**cannot be made non-public by it**). D3's user-confirmed
**target-eligibility rule** enforces the pinned⇒public invariant at both
ends: a pin may only be **set** on an enabled (public) version (designation
rejected otherwise; selection never enables implicitly), and pin protection
then blocks every non-public transition while designated. Automation can
never disable a current head outside succession (rule 4); a manual
head-disable — **including alias deletion on a stream head** (rule 5) —
**suspends the stream's approval**, and the next patch starts disabled until
renewed explicit approval. The **first version of a new major stream**
requires manual enablement (rule 2) — **amended per design gate G3
(proposed): a dedicated per-project automation-approval setting (default
off) may opt the project into configured-rule-based stream approval for new
majors**; with the setting on, a schema-matching new major's first version
auto-enables and serves; with it off (or no rule), manual enablement stands
(fail-closed default). **Merely creating a regex rule does not consent**
([15](15-regex-branch-tag-discovery.md)'s rules select refs only — its
consent-boundary negative asserts the disabled-new-major case; this plan
consumes the setting's on-case). Equal-rank versions never supersede (rule
7); standalone labels never cross-supersede (rule 8); re-publishing a lower
version never displaces the head (rule 6). The amended rule 3 note: retirement
is additionally bounded by this plan's **per-project automation-retirement
setting (M6; default = the decided behavior)** — no change to the clause
itself, which continues to govern when the setting is on.

**Design gate (this plan's own, open — recorded for this plan's review):**
the automation-retirement setting's **off→on transition** — whether a
version superseded while the setting was off is retro-actively retired at
switch-on, or retirement resumes only at its next trigger (a new higher
publish, or a last-pin removal while the setting is on) — is a bounded
detail this plan owns and records before execution; the **proposed value**
(review-adjustable at this plan's review — never an owner mandate) is the
trigger-based semantics rule 3 already covers — a version superseded while
the setting was off **stays public when the setting is switched on** and
retires only at its next trigger — and this plan's Testing and Acceptance
sections carry the off→on transition bullets asserting exactly that value;
if the review adjusts the value, the gate's record and those two bullets
change with it. No other transition behavior is inferred or claimed.

## Goal & bounded outcome

When a publication for a higher version (per D2's precedence, established via
[05](05-branch-tag-version-mapping.md)'s recorded source-ref identity — its
scope item 4 — and its mapped labels) deploys **in an approved stream**, the
successor auto-enables and the superseded version's publication is
automatically disabled (via [01](01-serving-publication-gating-and-version-enablement.md)'s
reversible flag) instead of serving stale content beside the new one —
**unless a D3 pin protects it**, in which case retirement is deferred and
**catches up at the moment its last pin is removed, only while retirement
is enabled (M6)** (D3) — **and unless the
project's automation-retirement setting is off (M6)**, in which case
successors still auto-enable while the previous head stays public. Bounded:
one automatic transition (disable the superseded, enable the successor) with
audit and the same manual re-enable path 01 provides; the two per-project
settings (automation-retirement per M6; automation-approval consent per G3)
with their audit and tiers; nothing is deleted.

## Scope

1. The precedence-driven disable described above, per (project, language)
   scoping question: whether "superseded" compares within a language only or
   across languages is a review-recorded sub-decision derived from D2's
   total-order clause — not pre-chosen here.
2. **Per-project automation-retirement setting (M6):** auto-retirement
   **on/off**, default = the **decided behavior** (on: rule 3 retirement as
   above). **Off = successors auto-enable while the previous head stays
   public** (the requirement's configurable opt-out — HV-FUNC-2's "can be set
   to" and HV-CONF-3a's "can configure"). The setting joins
   [07](07-operation-authorization-enforcement.md)'s operation table
   (maintainers of the project + staff, M8; enforced inside the service
   function at this plan's own landing, fail-closed when identity cannot be
   resolved). **D3 pin protection and D2 rule 4 head protection bound the
   setting in all states** — with the setting off, retirement never fires
   (the head keeps its public state), and pin protection still applies to
   every state; with the setting on, retirement is bounded exactly as rule 3
   says. "Removal" is a reversible disable, never deletion, in every state.
3. **Automation-approval consent setting (G3 — the new-major opt-in):** the
   **dedicated per-project setting (default off)** that opts the project into
   configured-rule-based stream approval for new majors; with it **on**, a
   schema-matching new major's first version auto-enables and serves; with
   it **off**, the first version of a new major stream requires manual
   enablement (the fail-closed default; [15](15-regex-branch-tag-discovery.md)'s
   consent-boundary negative asserts the off-case). The **stream-approval
   state records its source** (manual first-enable vs. the configured
   setting). The setting's tier and audit are the same M8 treatment as item
   2. Suspension semantics (rules 4–5) are unchanged in all states.
4. Audit: every automatic disable records its cause (superseded by version X
   via ref Y) in the event payload (no secrets); every setting mutation is
   audited with actor attribution.
5. Interaction with layout/moves: moves preserve membership (01); disabling
   does not interact with move state machines beyond the flag they already
   respect.

## Non-goals

- Deleting superseded publications or their objects (reversible disable only —
  the requirement's word is "disable"/"removal" configured as a disable;
  "retained, never deleted").
- Choosing precedence — D2's.
- The enablement flag and its serving gate — [01](01-serving-publication-gating-and-version-enablement.md)'s.
- Ref discovery/mapping — [05](05-branch-tag-version-mapping.md)/[15](15-regex-branch-tag-discovery.md)'s.
- Marker/pin storage — [09](09-default-version-marker-redirects-and-root-redirect.md)'s (this
  plan reads pin state; it never writes it).

## Proposed approach

A post-finalize hook in the publish flow (inside `finalize_upload`'s
transaction, or an immediately-following audited step — an engineering option
settled at review; both must be atomic with respect to the finalize) computes,
per D2's precedence and the **source-ref identity 05 records on the
publication** (ref type and ref name), which *other* publications of the
project are superseded by the just-published version, and disables them
through 01's toggle function (so each disable carries the same audit event
type and reversibility as a manual disable) — **gated by the project's
automation-retirement setting (M6; the retirement motion runs only with the
setting on — default — and skips the disable with it off while the successor's
auto-enable still runs)**. No deletion occurs — superseded publications stay
recoverable (re-enable) by design. The succession check reads D3's pin state
(via [09](09-default-version-marker-redirects-and-root-redirect.md)'s marker
storage — **hard dependency**): a pinned superseded version stays public and
its retirement catches up when its last pin is removed — **only while
retirement is enabled (Scope item 2: retirement never fires while the
setting is off; a last-pin removal in the off state changes nothing)**.
**Stream-approval
state** (per project and major line) is recorded: set when a stream's first
version is manually enabled (D2 rule 2) **or auto-set when the G3
automation-approval setting is on and a configured rule matches the new
major** (the state records its source); suspended by a manual head-disable
or a head-alias deletion (rules 4–5), and renewed by explicit approval —
while suspended, automation-published successors start disabled.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** D2, 01, 05, 09, 15 — the lifecycle; the toggle; the recorded source-ref identity; pin storage; discovery eligibility.
- Ordering note: prerequisites D2/01/09/05/15 complete first; every successor
  publish carries 05's recorded source-ref identity under the cutover pair
  (via the chain through 15/14/08); no test of this plan asserts a
  publication under any held state — none exists. No coupled-landing mechanism of any kind exists (the [README](README.md)
  ordering contract).
- Coordination (soft): [04](04-versioning-schema-and-ordering.md) (the
  ordering helper is the only precedence implementation — never re-implemented
  here; its alias machinery delivers the head-alias-deletion signal this
  plan's rule-5 suspension consumes);
  [07](07-operation-authorization-enforcement.md) (both settings join its
  operation table — the standing rule).

## Affected components

`doc_hosting/registry/services.py` (post-finalize disable step, reusing 01's
toggle; the stream-approval state transitions; the two settings' service
functions and tier checks), `doc_hosting/registry/models.py`
(**stream-approval state** — per project and major line, with its recorded
source; **the automation-retirement and automation-approval settings**),
`tests/unit/`.

## Data model change & development-reset expectation

Schema change: the **stream-approval state** (per project and major line:
approved / suspended, with its recorded source — manual first-enable vs. the
configured setting) and the **two per-project settings**
(automation-retirement on/off; automation-approval consent on/off), recorded
on fresh state; no backfill proposed or permitted. It also consumes 01's
`Publication.enabled` and **05's recorded source-ref identity** (see those
plans' reset expectations).

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Fail closed: precedence that cannot be computed (unordered pair per D2)
  disables nothing — never guesses a supersession.
- The automatic path uses exactly the audited toggle 07 authorizes for
  maintainers; it gains no privileged bypass.
- No reader-visible stale-content window beyond 01/02's guarantees: the
  disable applies to the publication, orthogonal to 02's atomic switch.
- Both settings are bounded by D3 pin protection and D2 rule 4 head
  protection in **all** states — no setting value can let automation
  disable a head outside succession or touch a pinned version.

## Rollback

Revert the commits; disabled-by-automation publications re-enable through 01's
manual toggle. The stream-approval state and both settings are disposable
under the development reset above. **Guard-retention note (standing rule
1):** the head-protection and suspension rules are guards against unwanted
non-public transitions; a rollback that removed them while the automation is
wired would let automation disable heads — so once this plan has landed,
rollback retains the guard commits or stops the publish/automation routes
first and proves with the negative tests that a head is still never
auto-disabled outside succession and a suspended stream's successor still
starts disabled. The reset is never the protection. No data implications:
nothing is deleted by this plan in any state.

## Testing plan

**Ordering note:** this plan lands last in the enabled-stream chain (its
prerequisites complete first); every successor publish carries
[05](05-branch-tag-version-mapping.md)'s recorded source-ref identity under
the cutover pair. No coupled-landing mechanism of any kind exists
(the [README](README.md) ordering contract).

- Unit: publishing a higher version **in an approved stream** — carrying
  05's recorded source-ref identity — auto-enables the successor and disables
  the superseded head in the same motion (with the automation-retirement
  setting **on**, the default decided behavior); each disable is audited with
  its cause; a manual re-enable persists (the automation must not re-disable
  without a new, higher publish).
- Unit (**automation-retirement setting off — M6's acceptance):** with the
  setting **off**, a superseded head **remains public** while the successor
  auto-enables; **pin protection still applies** in this state (a pinned
  version is protected exactly as before); the setting's mutation is audited
  and maintainer+staff tier (fail-closed for other identities).
- Unit (**automation-approval setting on — G3's positive):** with the setting
  **on**, a **schema-matching new major's first version auto-enables and
  serves** (e.g. `2.0.0` after `1.x`, with a configured rule matching);
  the stream-approval state **records its source** (the configured setting,
  vs. the manual-first-enable source recorded in the rule-2 case); the
  setting's mutation is audited and maintainer+staff tier.
- Unit: a **pinned** superseded version (set `stable`/`latest` marker or
  independently-set `default` pin) is **not** retired; its retirement
  **catches up** when the last pin is removed — **only while retirement
  is enabled** (D3).
- Unit (**retirement-off + last-pin removal — the off-negative (M6)**):
  with the automation-retirement setting **off**, a superseded version's
  last pin being removed **changes nothing** — the version **keeps its
  public state** (retirement never fires while the setting is off;
  Scope item 2), audited only for the pin mutation itself.
- Unit (**the off→on transition — this plan's recorded gate value**): a
  version superseded while the automation-retirement setting was **off**
  stays public when the setting is switched **on** — retirement resumes
  only at its next trigger (a new higher publish, or a last-pin removal
  while the setting is on); nothing is retro-actively retired at
  switch-on (the Design gates section records this as this plan's own
  open gate with this proposed value).
- Unit (**head-alias deletion suspends approval — this plan's explicit
  transition test**): with [04](04-versioning-schema-and-ordering.md)'s
  alias machinery and [09](09-default-version-marker-redirects-and-root-redirect.md)'s marker
  storage landed, deleting the custom alias of a stream's **head** version
  counts as a manual head-disable (D2 rule 5): the stream's approval is
  **suspended**, and the next automation-published patch in that stream
  **starts disabled** until renewed explicit approval. (The pin-protected
  alias-delete *prevention* is 09's landing criterion, not this test's
  subject.)
- Unit: automation never disables a current head outside succession (D2 rule
  4); a manual head-disable — including head-alias deletion (rule 5) —
  suspends the stream's approval and the next automation-published patch
  starts disabled until renewed explicit approval; with the
  automation-approval setting **on**, a suspended stream's successors still
  start disabled (suspension overrides the consent setting — the state
  machine separates them).
- Unit: the first version of a new major stream **with the automation-approval
  setting off** starts disabled and requires manual enablement (rule 2 —
  the fail-closed default; mirrored as [15](15-regex-branch-tag-discovery.md)'s
  consent-boundary negative); equal-rank versions (rule 7) and standalone
  labels (rule 8) are never auto-disabled; re-publishing a lower version
  never displaces the head (rule 6).
- Unit: the stream-approval state is **persisted** (approved/suspended + its
  recorded source, per project and major line, survives process restarts); a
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
      identity recorded by 05) auto-enables and disables exactly the
      publications D2's precedence marks superseded (with the
      automation-retirement setting on — the default decided behavior), each
      with an audited cause — except pin-protected versions, whose retirement
      defers and catches up at last-pin removal — **only while retirement
      is enabled** (D3).
- [ ] **The automation-retirement setting (M6):** with the setting **off**, a
      superseded head remains public while the successor auto-enables —
      and pin protection still applies in that state; the setting is
      audited and maintainer+staff tier.
- [ ] **The off→on transition** (this plan's recorded gate value): a
      version superseded while the automation-retirement setting was off
      stays public when the setting is switched on, retiring only at its
      next trigger (a new higher publish, or a last-pin removal while the
      setting is on) — never retro-actively at switch-on.
- [ ] **The automation-approval consent setting (G3):** with the setting
      **on**, a schema-matching new major's first version auto-enables and
      serves; the stream-approval state records its source (setting vs.
      manual); suspension semantics unchanged; with the setting **off**, the
      rule-2 manual-enablement default stands.
- [ ] Superseded versions **that are actually retired** (retirement
      setting **on**, unpinned) return 404 (through 01's gate) while the
      new version serves; **with the setting off, or a protecting pin,
      superseded versions remain public**; nothing is deleted (retained,
      recoverable) in any state.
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

D2's and D3's amended resolutions (linked); the scoping and placement decision
records; CI run link including the audit-payload assertions and both
settings' state matrices.
