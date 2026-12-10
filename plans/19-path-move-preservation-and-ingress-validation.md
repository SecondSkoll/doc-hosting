# Plan 19 — Path-move preservation and ingress validation runbook

## Status

Proposed — not implemented.

## Traceability

SC-4 (preservation), VG-5 (co-owner with [24](24-ingress-cdn-validation.md)).

## Background & evidence

- SC-4 ("Implemented within the service"): moves are a **current, tested
  feature** — `PathMigration`/`LayoutChange` are resumable, audited state
  machines with persisted `key_mapping`s
  ([`models.py:187–267`](../doc_hosting/registry/models.py)); a unit test
  moves `docs` to `project-2/docs`, verifying copy, root switch, the
  old-root 301 redirect, old-key deletion, and the audit events
  ([`tests/unit/test_root_migration.py:65–105`](../tests/unit/test_root_migration.py)).
  The greenfield baseline names move preservation explicitly.
- SC-4's open half: "Routing an example such as `ubuntu.com/<project>/docs/`
  to this service still depends on external ingress configuration, which was
  not tested" — the VG-5 gap.

## Decision gates

None.

## Goal & bounded outcome

1. A **regression charter** that pins the move feature's current behavior and
   defines its required behavior once
   [01](01-serving-publication-gating-and-version-enablement.md) lands — so
   that no later plan regresses moves. No move-machinery rewrite: this plan
   changes no move code.
2. An **external ingress validation runbook** for routing
   `ubuntu.com/<project>/docs/`-style paths to this service — the executable
   procedure that [24](24-ingress-cdn-validation.md) runs (co-owning VG-5).

## Scope

1. Charter (documented in this plan's execution notes and asserted by tests):
   - *Current behavior (verified today):* a move copies **all** keys under the
     old root (`run_root_migration` builds its mapping from
     `storage.list_keys`, [`services.py:1833–1837`](../doc_hosting/registry/services.py)),
     so stray keys move too and serving follows the new prefix.
   - *Required post-01 behavior:* the move still copies the keys it copies,
     but **serving serves member-mapped keys only** (01's contract: membership
     travels for member source keys; copied strays never serve). The charter
     documents this current-vs-required difference explicitly, and the
     post-01 test set must assert it.
   - *Required post-01 switched-state behavior:* a moved **member** key
     serves while the move is in the `switched` state — serving moves to the
     new root in the switch transaction, while the old-key delete phase can
     fail or stay resumable (`services.py:1841–1906`; `LayoutChange`
     behaves the same at `:1330–1379`) — per contract clause (b), which
     grants membership at *switched or completed*.
   - *Post-02 pointer model:* when [02](02-atomic-publication-content-switch.md)
     lands, live content sits behind the publication pointer, so the move and
     layout key walks operate on the pointer-resolved space (02's scope). The
     charter is updated with the pointer-model move semantics as part of 02's
     option review; the invariant this charter owns across all states —
     member-mapped keys serve, strays never do — is unchanged.
   - *Fixture note:* existing move/serving fixtures that place objects
     outside any manifest (e.g. the `project` fixture's `usage/index.html` at
     [`tests/unit/conftest.py:269`](../tests/unit/conftest.py)) are
     reworked per [01](01-serving-publication-gating-and-version-enablement.md)'s
     intent-preserving rule — objects join the fixture's manifest; assertions
     are never deleted or weakened.
   - *Invariants regardless of 01/02:* redirect-after-move (301, suffix
     preserved), root switch atomicity and retryability, deletion of exactly
     the mapped old keys, and the three audit events — all asserted by the
     existing test and its post-01/post-02 extensions.
2. Runbook: prerequisite state (a claimed project with a published version), a
   concrete external ingress configuration example (host/path routing to the
   service for `<project>/docs/`), the request sequence to verify (project
   page, version page, redirect after a move, 404 for unknown roots), and the
   CDN-freshness observations to record (cache behavior on publish and on
   redirect) — written so 24 executes it verbatim and records results.

## Non-goals

- Rewriting or extending the move machinery (it is current and preserved; 01's
  membership extension is 01's scope).
- Implementing or configuring actual ingress — 24 executes; external
  infrastructure changes are out of scope for this plan set's repository.
- Latency benchmarking — [25](25-latency-benchmark.md).

## Proposed approach

The charter is test-enforced: extend `tests/unit/test_root_migration.py` with
the post-01 cases the charter names (executed with 01; tracked as a
coordination item there) and document the charter text alongside. The runbook
is a step-by-step document delivered with this plan; 24 attaches its executed
results.

## Dependencies & coordination

- Hard dependencies: none.
- Coordination (soft): [01](01-serving-publication-gating-and-version-enablement.md)
  (membership-preserving moves land there under this charter's definitions);
  [02](02-atomic-publication-content-switch.md) (its pointer model changes
  what the move/layout key walks see; this charter is updated with the
  pointer-model move semantics as part of 02's option review);
  [24](24-ingress-cdn-validation.md) (executes the runbook);
  [07](07-redirects-above-one-version.md) (its above-version redirects must
  move-rewrite correctly — covered by the charter's redirect invariants).

## Affected components

`tests/unit/test_root_migration.py` (charter test extensions, landed with 01),
this plan's runbook document (execution notes), no production code.

## Data model change & development-reset expectation

N/A — no schema change; the charter and runbook are documentation/tests only.

## Security considerations

- The charter's redirect invariants preserve the existing protections
  (reserved namespaces, loop/hop limits, root-shadow exceptions scoped to the
  migrating project) — a regression in any is a charter violation.
- The runbook operates against disposable development infrastructure only
  (greenfield baseline) and records no secrets (ingress examples use
  placeholder hosts).

## Rollback

Charter tests and runbook are additive; reverting them restores today's test
surface. No product impact.

## Testing plan

- The charter's assertions *are* the tests (existing
  `:65–105` case plus the post-01 member/stray cases defined in Scope item
  1); the runbook itself is validated by 24's execution.

## Acceptance criteria

- [ ] The charter is documented (current vs. required move-serving behavior,
      including the switched-state and post-02 pointer-model entries) and
      every invariant it names is asserted by a test.
- [ ] The existing move test passes **unmodified while neither 01 nor 02 has
      landed**; once they land, only the charter-recorded, intent-preserving
      fixture/semantics updates apply — assertions are never deleted or
      weakened, and no move-machinery rewrite occurs (the machinery changes
      that land are 01's membership remap and 02's pointer-resolved key
      walks, each recorded in its own plan).
- [ ] The runbook is complete enough that 24 can execute it verbatim:
      prerequisites, configuration example, request sequence, and
      observations to record.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The charter text; test-run output including the extended cases; the delivered
runbook document; 24's executed results cross-linked when available.
