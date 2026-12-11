# Plan 30 — Path-move preservation charter and multi-domain ingress runbook

## Status

Proposed — not implemented.

**Plan type:** Engineering (charter) + Documentation (runbook). **Lineage:**
formerly plan 19 (renumbered and amended in the updated-requirements
replan; the runbook gains the multi-domain extension per A14; the charter
content is unchanged).

## Traceability

**Requirements (updated):** HV-CONF-2/2a, CORE-CONF-13b (the layout-change
redirect invariants), CORE-FUNC-1 (the ingress runbook's serving half);
supports CORE-CONF-7 (the layout machinery its charter preserves).

**Register:** A14 (the multi-domain extension). **Legacy IDs:** SC-4
(preservation), VG-5 (co-owner with [31](31-ingress-and-cdn-validation.md)) —
historical cross-reference only (the old assessment basis is a deleted
working-tree file; state at git `133a78f`).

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
- CORE-FUNC-1 (verbatim, `updated-requirements.md:20`): "The system serves
  HTML on specified paths on configured domains (e.g. `ubuntu.com`,
  `canonical.com`, `snapcraft.io`, `charmhub.io`, `rock.store`,
  `pkg.store`) in a way that meets the needs of Canonical's web team" —
  the six named domains' routing configuration had no runbook artifact
  (A14).

## Decision gates

None. (The **web team's testable criteria are gathered as an execution-time
evidence input** — nothing about their needs is invented here; and the TLS
posture for any domain that requires it is
[24](24-tls-and-external-ingress-posture.md)'s, referenced where needed.)

## Goal & bounded outcome

1. A **regression charter** that pins the move feature's current behavior and
   defines its required behavior once
   [01](01-serving-publication-gating-and-version-enablement.md) lands — so
   that no later plan regresses moves. No move-machinery rewrite: this plan
   changes no move code.
2. A **multi-domain external ingress validation runbook** for routing
   `ubuntu.com/<project>/docs/`-style paths to this service — the executable
   procedure that [31](31-ingress-and-cdn-validation.md) runs (co-owning
   VG-5) — **extended per-domain (A14): per-domain routing configuration
   examples and request sequences for the six named domains**.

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
   - *Post-19 retained-build interplay:* when
     [19](19-build-level-rollback-primitive.md) has landed, moves operate on
     the pointer-resolved space including the retained-pointer slot per its
     recorded rules — the charter's invariant is unchanged.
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
   redirect) — written so 31 executes it verbatim and records results.
3. **Multi-domain extension (A14):** the runbook gains **per-domain routing
   configuration examples and request sequences for the six named domains**
   (`ubuntu.com`, `canonical.com`, `snapcraft.io`, `charmhub.io`,
   `rock.store`, `pkg.store` — **placeholder hosts on disposable
   infrastructure**; the web team's testable criteria are **gathered as an
   execution-time evidence input** before the exercise; nothing is asserted
   about external infrastructure beyond what the exercise verifies; the TLS
   posture per [24](24-tls-and-external-ingress-posture.md) is referenced
   where a domain requires it). **The runbook's routing examples exclude
   the control plane from every content host** (adversarial review round 3,
   finding 2): no example routes `/manage` or the maintainer surface onto a
   docs host, and no example serves documentation on a control-plane host —
   each example's host either serves content or the control plane, never
   both. **Gated projects (per the owner-approved dedicated-origins ruling,
   [41](41-read-access-gating-login-required-projects.md)/[D7](decisions/D7-reader-identity-and-read-access-policy.md))
   are routed on a dedicated gated-content origin per gated project** —
   recorded as **provisional routing primitives and future-gated topology
   documentation only**: gated projects do not exist at this plan's own
   landing ([41](41-read-access-gating-login-required-projects.md) is
   later — this plan **does not assert, test, or require 41's gated
   behavior at its own landing**); the runbook documents the routing
   primitives (a dedicated origin per gated project, the control-plane
   exclusion, and the move machinery carrying a binding) so **41's later
   exercise has a documented procedure**, and **41 owns the full
   gated-origin proof** on the routing that has already landed. **Public
   projects retain the shared-host path layouts of CORE-FUNC-1
   unchanged** (the owner-approved layout refinement: public paths
   unchanged; gated projects get the dedicated origin).

## Non-goals

- Rewriting or extending the move machinery (it is current and preserved; 01's
  membership extension is 01's scope).
- Implementing or configuring actual ingress — 31 executes; external
  infrastructure changes are out of scope for this plan set's repository.
- Inventing the web team's criteria (gathered as an execution-time evidence
  input — A14's clarification).
- Latency benchmarking — [36](36-build-ready-to-publicly-served-benchmark.md).

## Proposed approach

The charter is test-enforced: extend `tests/unit/test_root_migration.py` with
the post-01 cases the charter names (executed with 01; tracked as a
coordination item there) and document the charter text alongside. The
runbook is a step-by-step document delivered with this plan; 31 attaches its
executed results. The multi-domain extension is authored with placeholder
hosts and a criteria-gathering step that precedes the exercise (the gathered
criteria are the exercise's evidence input).

## Dependencies & coordination

- **Prerequisites (hard dependencies):** none.
- Ordering note: this plan has no prerequisites (placed by theme where soft
  coordinations are satisfiable); its charter tests ride 01/02's landings
  as recorded coordination items, and the runbook's execution is 31's. No coupled-landing mechanism of any kind exists (the
  [README](README.md) ordering contract).
- Coordination (soft): [01](01-serving-publication-gating-and-version-enablement.md)
  (membership-preserving moves land there under this charter's definitions);
  [02](02-atomic-publication-content-switch.md) (its pointer model changes
  what the move/layout key walks see; this charter is updated with the
  pointer-model move semantics as part of 02's option review);
  [19](19-build-level-rollback-primitive.md) (the retained-pointer slot's
  move interplay, recorded per its rules);
  [31](31-ingress-and-cdn-validation.md) (executes the runbook — hard edge,
  recorded there);
  [10](10-redirects-above-one-version-maintainer-surface.md) (its
  above-version redirects must move-rewrite correctly — covered by the
  charter's redirect invariants);
  [24](24-tls-and-external-ingress-posture.md) (the TLS posture the
  per-domain examples reference where a domain requires it).

## Affected components

`tests/unit/test_root_migration.py` (charter test extensions, landed with 01),
this plan's runbook document (execution notes), no production code.

## Data model change & development-reset expectation

N/A — no schema change; the charter and runbook are documentation/tests only.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The charter's redirect invariants preserve the existing protections
  (reserved namespaces, loop/hop limits, root-shadow exceptions scoped to the
  migrating project) — a regression in any is a charter violation.
- The runbook operates against disposable development infrastructure only
  (greenfield baseline) and records no secrets (ingress examples use
  placeholder hosts); the web team's gathered criteria are recorded as
  evidence, never as invented requirements.

## Rollback

Charter tests and runbook are additive; reverting them restores today's test
surface. No product impact.

## Testing plan

**Ordering note:** the charter's tests are the plan's deliverable; the
runbook's execution is [31](31-ingress-and-cdn-validation.md)'s (hard edge).
No coupled-landing mechanism of any kind exists (the
[README](README.md) ordering contract).

- The charter's assertions *are* the tests (existing
  `:65–105` case plus the post-01 member/stray cases defined in Scope item
  1); the runbook itself is validated by 31's execution.

## Acceptance criteria

- [ ] The charter is documented (current vs. required move-serving behavior,
      including the switched-state, post-02 pointer-model, and post-19
      retained-build entries) and every invariant it names is asserted by a
      test.
- [ ] The existing move test passes **unmodified while neither 01 nor 02 has
      landed**; once they land, only the charter-recorded, intent-preserving
      fixture/semantics updates apply — assertions are never deleted or
      weakened, and no move-machinery rewrite occurs (the machinery changes
      that land are 01's membership remap and 02's pointer-resolved key
      walks, each recorded in its own plan).
- [ ] The runbook is complete enough that 31 can execute it verbatim:
      prerequisites, configuration example, request sequence, and
      observations to record — **including the six-domain per-domain
      routing examples and request sequences (placeholder hosts) with the
      criteria-gathering step** (A14).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The charter text; test-run output including the extended cases; the delivered
runbook document (with the multi-domain extension); 31's executed results
cross-linked when available; the gathered web-team criteria recorded as the
exercise's evidence input.
