# Plan 02 — Atomic publication content switch

## Status

Proposed — not implemented.

**Plan type:** Engineering. **Lineage:** kept plan 02 (amended in the
updated-requirements replan; no renumbering).

## Traceability

**Requirements (updated):** CORE-FUNC-4 (the atomic visibility flip on
update), CORE-REL-1, CORE-REL-2; supports CORE-FUNC-1 (the serving path
all served content flows through), CORE-FUNC-2 (the switch a stack-built
set updates through), CORE-PERF-2/3 (the pointer-flip and availability
sub-intervals of the owner-approved bounds).

**Legacy IDs:** RK-2, PB-3 (consistency half), RC-4, GD-3 — historical
cross-reference only (the old assessment basis is a deleted working-tree
file; state at git `133a78f`). Restates the contract v4 verbatim; canonical
owner is [01](01-serving-publication-gating-and-version-enablement.md).

## Background & evidence

- RK-2: "Finalize is not a live-content switch. It atomically updates database
  metadata after verification, but files are uploaded to the live prefix
  first. Interrupted replacement builds can expose mixed content."
- The earlier **local** experiment recorded as `HA_PRODUCTION_ASSESSMENT.md:33–38`
  (deleted working-tree file; state at git `133a78f`, re-anchored per A19)
  recorded the sequence `before-new-upload: 200 old` → `during-incomplete-upload: 200 new`
  → `incomplete-finalize: 409` → `after-failed-finalize: 200 new`; this plan
  cites that documented risk and does not re-run it. The current read/write
  paths remain consistent with it: uploads write directly to URL-shaped live
  keys (`_publication_key_prefix`, [`services.py:303–312`](../doc_hosting/registry/services.py);
  presigned exact-key URLs issued in `begin_upload`,
  [`services.py:389–399`](../doc_hosting/registry/services.py)) that serving
  reads ([`server.py:323–337`](../doc_hosting/server.py)).
- PB-3 rates "Rapid serving of new builds" Unverified with exactly this
  consistency risk; RC-4: "Make publication of replacement builds an atomic
  content switch before relying on rapid visibility or adding a cache."

## Decision gates

None. (The latency *measurement* policy is
[D5](decisions/D5-rapid-serving-latency-target.md)'s — DECIDED — not
implemented: the 15-minute owner-approved interval and its measurement-first
companion policy — and the benchmark is
[36](36-build-ready-to-publicly-served-benchmark.md)'s; this plan needs
neither to make the switch atomic.)

## Goal & bounded outcome

Uploads for a (project, language, version) publish to a staging prefix that is
never publicly servable; `finalize` atomically (single transaction) records
served-object membership and flips the live pointer so that readers see either
the entire previous build or the entire new build — never a mixture. A
failed or interrupted finalize leaves the previous pointer, membership, and
served content byte-identical. This closes RK-2 and the consistency half of
PB-3; the measurement half moves to D5/36.

**Publication-to-Served-Object Contract (v4 — restated verbatim from
[01](01-serving-publication-gating-and-version-enablement.md), which owns it):**

> An object served for project P at P's current live prefix is eligible **only** if its key is a member of the served-object set of a completed, enabled Publication of P. Membership is established exclusively by:
> (a) **Finalize path** — at finalize, the verified manifest of the completed UploadSession for that (project, language, version) is recorded as the publication's served-object membership;
> (b) **Move path** — a switched or completed PathMigration/LayoutChange carries membership through its `key_mapping` for source keys that were already members (moves **preserve** membership; they never **confer** it on copied stray keys). Membership transfers in the move's **switch** transaction: serving moves to the new root/prefix at the `switched` state, while the old-key delete phase can still fail or stay resumable.
> **There is no bootstrap, import, provenance-matching, or attestation channel.** The project is not deployed; pre-gate development data is reset or discarded by explicit developer action, never migrated. Serving never derives eligibility from object existence under a prefix.

## Scope

1. **Staging-prefix upload flow — location requirement:** `begin_upload`
   issues presigned URLs for a staging location that is **outside every
   project root's listed key space** — the leading engineering option is a
   reserved staging namespace (a new reserved top-level segment, mirroring
   the existing `RESERVED_SEGMENTS` mechanism at
   [`paths.py:17`](../doc_hosting/paths.py)); an equivalent outside-roots
   location is admissible. This is a *requirement*, not a preference: staged
   bytes under a project root would (a) enter `_layout_change_mapping`'s key
   walk and trigger its stray-rejection 409
   ([`services.py:1068–1130`](../doc_hosting/registry/services.py) — every
    key under `{root}/` is listed and must be assignable to a publication),
     blocking layout changes, and (b) be copied wholesale by
     `run_root_migration`'s prefix copy (`:1833–1837`). Staged bytes must never
     be visible to either walk. Per-session vs. per-build staging layout is an
     engineering option. **This plan owns the staging namespace layout —
     including the partition contract that carries the opaque publication
     keys [04](04-versioning-schema-and-ordering.md) allocates for unsafe
     source names** (04 hard-depends on this plan and integrates into this
     layout — **one prefix scheme, never two conflicting ones** — equally
     never publicly servable).
2. **Atomic switch at `finalize_upload`**
   ([`services.py:477–574`](../doc_hosting/registry/services.py)): one
   transaction records the new membership and flips the pointer the catch-all
   resolves through. Pointer representation is an engineering option (none
   pre-chosen): a pointer field on `Publication` (live prefix recorded at
   finalize) vs. a dedicated indirection the serving gate resolves.
3. **Pointer semantics (stated, with machinery consequences):** the switch is
   atomic only if visibility flips in the control plane, so **live content
   moves behind a pointer** — serving resolves the base key through the
   publication's pointer rather than deriving it from the URL shape. The
   alternative (copy-on-switch into URL-shaped live keys, keeping today's
   key derivation) is **rejected for this plan's goal**: an S3 copy sequence
   is not transactional across keys, so a mid-copy failure exposes mixed
   content — the exact RK-2 property this plan exists to remove. Consequence,
   in this plan's scope: the move and layout machinery, which today assume
   every key under `{root}/` is URL-shaped, must operate on the
   pointer-resolved key space — **scoped changes to `_layout_change_mapping`
   (`:1068–1130`) and `run_root_migration`/`run_layout_change` key walks are
   part of this plan's implementation scope**, coordinated with
   [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)'s charter (which
   records the post-02 move semantics when this plan's option review lands).
4. **Interaction with 01's machinery:** enable/disable and move-membership
   checks operate on the *pointer-resolved* publication keys only; staged
   bytes have no membership and are never servable. A finalized publication
   may still start **disabled** (D2 rule 1 — including publishes stored
   non-public pending serving-name collision resolution, D2's
   markers-and-aliases clause): the pointer flip and the enablement state
   are orthogonal, and serving is decided by 01's gate, never by the pointer
   alone. The atomic switch is therefore exercised in two scenarios (testing
   below): an **already-enabled existing version's replacement** (flips
   visibility atomically) and a **freshly created version** (flips pointer +
   membership with **no** visibility until explicit enablement).
5. **Staging lifecycle — superseded, abandoned, and expired sessions:**
   - *After a successful switch:* the superseded build's keys (the previous
     pointer's target) and any staged leftovers are cleaned by a documented,
     explicit step (engineering option: delete in finalize vs. operator sweep).
   - *Abandoned or expired sessions* (`expires_at`,
     [`models.py:133`](../doc_hosting/registry/models.py)): their staged
     bytes are cleaned by a **guarded, audited mechanism confined strictly to
     the staging namespace** — an operator-triggered cleanup or a TTL sweep
     over staging keys only, recording deleted counts; it can never touch
     live/published content (which lives behind the pointer, outside staging),
     and it is never an automatic deletion of live data (greenfield baseline).
     The exact mechanism is an engineering option settled at review; the
     confinement and audit requirements are not optional. **Coordination:**
     the guarded cleanup also skips the retained rollback targets that
     [19](19-build-level-rollback-primitive.md) later keeps under its bounded
     retention policy (19's landing amends this plan's guarded cleanup to
     that extent — confinement and audit requirements unchanged).

## Non-goals

- The membership/eligibility semantics themselves ([01](01-serving-publication-gating-and-version-enablement.md) owns them).
- Measuring latency or setting a target ([D5](decisions/D5-rapid-serving-latency-target.md), [36](36-build-ready-to-publicly-served-benchmark.md)).
- No historical migration or grandfathering of pre-existing live-prefix keys —
  the pointer model is introduced on fresh state (see below).
- CDN/cache design beyond keeping the switch cache-correct.
- The opaque internal identity for unsafe source names itself —
  [04](04-versioning-schema-and-ordering.md) owns that allocation; this plan
  owns the staging **layout** it partitions (a single prefix scheme — 04
  integrates by hard dependency; the identity's keys are carried unchanged).

## Proposed approach

Reuse the existing verified session state machine: begin stores the staging
`key_prefix` (outside all project roots per Scope item 1); finalize's
per-object verification (`_verify_upload_object`,
[`services.py:410–452`](../doc_hosting/registry/services.py)) already runs
against the session's prefix and needs no semantic change — it verifies
*staged* bytes instead of live bytes; the same transaction that completes the
session and registers the publication (already atomic, `:504–574`)
additionally flips the pointer. Move flows (`run_root_migration:1769–1906`,
`run_layout_change:1280–1377`) keep their copy/switch/delete shape, but their
key walks are updated per Scope item 3 to the pointer-resolved space; the
membership remapping (landed via 01) keeps member-only mappings valid across
the switch, and 30's charter records the updated move semantics.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 01 — the switch flips the membership record 01 introduces.
- Ordering note: prerequisite 01 completes first; this plan's
  publish-exercising landing tests are **state-aware
  pre/post-[08](08-minimal-publish-credential-cutover.md)** (before plan 08
  the legacy pair, after it the cutover pair), and the recorded run states
  which applied. No coupled-landing mechanism of any kind exists
  (the [README](README.md) ordering contract).
- Coordination (soft): [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)
  (its charter gains the post-02 pointer-model move semantics as part of this
  plan's option review — the charter owns the invariant, this plan supplies
  the semantics), [36](36-build-ready-to-publicly-served-benchmark.md)
  always runs on this plan's landed pointer model (via 16's chain — the
  in-force benchmark environment; no other variant exists at 36's
  execution),
  [04](04-versioning-schema-and-ordering.md) (**hard-depends on this plan**:
  its opaque publication keys integrate into this plan's staging namespace
  layout — one prefix scheme, never two conflicting ones, never publicly
  servable in either plan), [19](19-build-level-rollback-primitive.md) (its
  retained-build pointer extension consumes this plan's pointer model and
  amends the staging cleanup confinement — recorded there).

## Affected components

`doc_hosting/registry/services.py` (`begin_upload`, `finalize_upload`,
`_verify_upload_object` call path, `_layout_change_mapping:1068–1130`,
`run_root_migration`/`run_layout_change` key walks, cleanup helper),
`doc_hosting/registry/models.py` (`UploadSession.key_prefix` semantics;
pointer representation per chosen option), `doc_hosting/server.py` (catch-all
resolves through the pointer), `doc_hosting/paths.py` (a reserved staging
segment, if that option is chosen), `doc_hosting/storage.py` (no new
operations required: copy/delete/list exist), `scripts/publish.py` (no
change — the publisher already uses the returned presigned URLs),
`tests/unit/` (uploads, serving, moves, cleanup).

## Data model change & development-reset expectation

Schema change: the pointer representation (per chosen option) and the changed
meaning of `UploadSession.key_prefix`. The pointer model is introduced on fresh
state; there is no grandfathering of existing live-prefix objects into the new
model — that would be a backfill, which is not permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Staged prefixes are never publicly servable before the switch: the catch-all
  resolves only the live pointer, and staged keys carry no membership (contract
  clause (a) applies at finalize only).
- Presigned URLs remain exact-key and checksum-bound; staging changes *where*
  they point, not their per-key restrictions.
- Fail closed: any finalize failure (verification, expiry, drift) leaves the
  previous build fully visible and the new build fully invisible.
- **Cleanup confinement:** the staging-lifecycle cleanup (Scope item 5) may
  delete keys **only inside the staging namespace**; it can never reach
  published content behind the pointer, it records what it deleted (audited
  counts), and it is never an automatic deletion of live data.
- No secrets are logged; audit events record the switch with pointer
  identifiers, not content.

## Rollback

Revert the commits and reset the development state per the expectation above.
Because failed finalizes never touch the live pointer, a partial rollout cannot
leave mixed reader state; rollback restores the previous pointer trivially.
**Guard-retention note (standing rule 1):** this plan's staging confinement
and the finalize-transaction shape are not authorization guards — reverting
them restores the documented RK-2 *consistency* risk but crosses no
authorization boundary — so a plain revert + reset is the safe path here,
unlike the guard-owning plans (01/05/07/08/14). The revert must keep
[01](01-serving-publication-gating-and-version-enablement.md)'s serving gate
intact (01's own rollback rule governs it).

## Testing plan

**Ordering note (state-aware):** every test here is an **integration
exercise against the actual service** under whichever credential model is
live at execution — before [08](08-minimal-publish-credential-cutover.md) the
legacy pair, after it the cutover pair; the recorded run states which
applied. Fixture-created state (e.g. 01's enabled-publication fixture) is
**stage-fixture setup**, distinct from the integration behavior asserted —
the two are labeled per test below. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- Unit: upload files to the staged prefix mid-session and assert none is
  reachable through the catch-all; assert the prior build still serves.
- Unit: interrupted/failed finalize (object missing, manifest drift, expiry —
  the existing 409 paths at `services.py:521–540`) leaves the previous
  pointer, membership, and served content byte-identical (compare fetched
  bytes before/after). **and appends a durable
  finalize-failure event written outside the rolled-back transaction**
  (the transaction's rollback does not erase it — adversarial finding 8:
  this plan owns the finalize-failure event that
  [21](21-maintainer-failure-notifications.md) consumes; the durability
  assertion is this plan's own acceptance, the notification is 21's).
- Unit (**already-enabled replacement — the atomic-switch case; integration
  against the actual service, using 01's fixture state as stage setup**): for a
  version that already exists and is **enabled** (fixture state from
  [01](01-serving-publication-gating-and-version-enablement.md): the
  publication exists and is explicitly enabled), a successful finalize flips
  serving to the new build atomically; every manifest key of the new build
  serves and no old-only key serves.
- Unit (**freshly created version — the disabled case; integration against
  the actual service**): a finalize that
  **creates** a version (D2 rule 1: it starts disabled) records the
  publication and its membership but **serves nothing until explicit
  enablement** (or an approved-stream successor per
  [16](16-superseded-version-auto-disable.md) — out of scope here): stored,
  not servable, immediately after finalize.
- Unit: enable/disable behaves identically before and after a switch
  (01's flag applies to the publication, not to a prefix).
- Unit: a member-only move mapping performed across a switch still serves at
  its destination.
- **Machinery compatibility (required):** with staged bytes present, a layout
  toggle does **not** 409 on staged strays and a root migration does **not**
  copy staged bytes (both walks see only the pointer-resolved publication
  keys) — regression tests against the live behaviors at
  `services.py:1068–1130` (stray → 409) and `:1833–1837` (copy all under
  prefix).
- **Abandoned-session lifecycle (required):** an expired/abandoned session's
  staged bytes are removed by the guarded cleanup, the deletion is audited
  with counts, **zero live objects are affected**, and a staged key is never
  servable at any point before or after cleanup.
- Concurrency: two finalizes for the same (language, version) — second is a
  replay or a 409 per existing rules; readers never see mixed content
  (assert across a transaction boundary).

## Acceptance criteria

- [ ] Partial uploads are never visible through the serving path at any point
      in a session's lifetime.
- [ ] A failed or interrupted finalize leaves the previously served build
      byte-identical (pointer, membership, and content unchanged).
- [ ] **The finalize-failure durable event is recorded** (cause + session
      identity + project; no secrets in the payload) and **survives the
      rollback** (written outside the rolled-back transaction, never
      erased by it) — this plan's producer output for
      [21](21-maintainer-failure-notifications.md), which owns the
      notification assertions (forward pointer).
- [ ] **Enabled-existing replacement:** after a successful finalize **of a
      replacement for an already-enabled version** (01 fixture state), the
      new build is fully visible and the old build's keys no longer serve.
- [ ] **Freshly created version:** a finalize that creates a **new** version
      (D2 rule 1) stores the publication + membership and serves **nothing**
      until explicit enablement — stored, not servable, immediately after
      finalize.
- [ ] Staged bytes live outside every project root's listed key space; a
      layout toggle does not 409 on staged content and a root migration does
      not copy staged content (demonstrated machinery-compatibility tests).
- [ ] Abandoned or expired sessions' staged bytes are cleaned by the guarded
      mechanism: staging-namespace-only, audited counts, zero live objects
      affected, never automatic deletion of live data.
- [ ] Enable/disable behaves identically pre- and post-switch; a publication
      finalized into the disabled state (D2 rule 1) serves nothing until
      explicitly enabled.
- [ ] Member-only move mappings remain valid across the switch.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

CI run link including the new atomicity/failure, machinery-compatibility, and
cleanup tests; the review decisions recording the chosen pointer
representation, the staging location (outside all project roots), and the
guarded cleanup mechanism; the updated 30 charter entry for post-02 move
semantics; a recorded sequence replicating the four-step scenario of the
earlier local experiment (`HA_PRODUCTION_ASSESSMENT.md:33–38` — deleted
working-tree file; the recorded sequence is either produced from the
git-shown copy at `133a78f` or a fresh recorded run, per A19) showing old →
new only after successful finalize.
