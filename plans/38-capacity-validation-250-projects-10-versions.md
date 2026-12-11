# Plan 38 — Capacity validation: 250 projects × 10 versions

## Status

Proposed — not implemented.

**Plan type:** Validation. **Lineage:** new plan created in the
updated-requirements replan (CORE-PERF-1's capacity requirement had no
validation artifact).

## Traceability

**Requirements (updated):** CORE-PERF-1 ("The system can support a minimum
of 250 projects, with a maximum of 10 versions each").

**Register:** A7 (the capacity gap). **Legacy IDs:** none (the old basis —
a deleted working-tree file, state at git `133a78f` — had no
capacity/scale planning; grep over the old set found zero
requirement-level capacity content).

## Background & evidence

- CORE-PERF-1 (verbatim, `updated-requirements.md:57`): "The system can
  support a minimum of 250 projects, with a maximum of 10 versions each"
  — no planned artifact addressed capacity/scale; D5 (even as amended) is
  a latency/interval record with no capacity content.
- The provisioning path is fully specified by the landed chain at this
  plan's execution: the approval model ([06](06-project-registration-and-approval-flow.md)),
  the bindings ([05](05-branch-tag-version-mapping.md)), the credential
  pair ([08](08-minimal-publish-credential-cutover.md)).

## Decision gates

None. (The environment and provisioning script are execution-time recorded
choices; raw timings are recorded as observations, never asserted as SLAs.)

## Goal & bounded outcome

A recorded exercise at the requirement's **full stated inventory** on the
**final secured system**: **250 projects, each with 10 published and enabled
versions** (2,500 publications) on a disposable deployment. Provisioning
method recorded (scripted through the service layer with staff
authorization per the [06](06-project-registration-and-approval-flow.md)
approval model; bindings per [05](05-branch-tag-version-mapping.md);
publishing per the [08](08-minimal-publish-credential-cutover.md)
credential pair).

## Scope

1. The recorded provisioning method: 250 approval-flow project creations
   (staff-authorized), their bindings, and 2,500 publishes — each version
   **explicitly enabled** (D2 rule 1 — no silent auto-enable shortcut; the
   enablement is scripted staff action per the recorded method).
2. The measured/recorded exercise:
   - (a) all 2,500 finalize calls succeed (assertive — no partial closure);
   - (b) serving correctness: a recorded random sample of objects across
     projects/versions serves byte-correct content;
   - (c) the versions API returns correct per-project groups at that
     inventory;
   - (d) raw timings recorded (observations, not SLA assertions).
3. The environment, exact commit, and credential model in force named in
   the record.

## Non-goals

- Load-testing beyond the stated inventory (the requirement names the bound;
  the exercise asserts exactly it, never an invented headroom).
- Any product change (findings route to follow-ups, never in-flight fixes).
- Latency gates — [36](36-build-ready-to-publicly-served-benchmark.md)/[37](37-configuration-span-exercise.md)'s
  (recorded timings here are observations).

## Proposed approach

Record the provisioning method and environment; script the 250×10 inventory
through the service layer (staff-authorized approvals, bindings, publishes
with the cutover pair, explicit enablements); record the finalize outcomes,
the serving-correctness sample, the versions-API checks, and the raw
timings; route any failure per the assertive acceptance below.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 05, 06, 08 — the bindings, approval model, and credential pair its provisioning uses.
- Ordering note: prerequisites 05/06/08 (and their chains) complete first;
  the exercise runs against a disposable deployment, with the recorded run
  stating the exact commit and the credential model in force. Soft:
  [36](36-build-ready-to-publicly-served-benchmark.md) (may share the
  environment proposal — noted, not required); [26](26-high-availability-topology.md)
  (if the exercise targets the HA topology — recorded either way). No coupled-landing mechanism of any kind exists (the
  [README](README.md) ordering contract).
- Coordination (soft): none beyond the soft edges above.

## Affected components

None in the repository (the provisioning is scripted through the service
layer at execution time — any script is execution-time utility work,
recorded); the disposable deployment (evidence).

## Data model change & development-reset expectation

N/A — no schema change; the exercise targets disposable development
infrastructure (its 2,500 publications are disposable data).

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The exercise publishes to a disposable deployment with the cutover pair;
  no secrets in recorded evidence.
- The provisioning uses authorized identities exactly as the recorded
  method states (staff approvals; scripted enablements) — the exercise
  changes no authorization.
- The workload is bounded by the stated inventory — no accidental
  load test of shared infrastructure.

## Rollback

Tear down the disposable environment (manual, documented); remove any
temporary provisioning script. No product impact.

## Testing plan

**Ordering note:** the exercise runs after prerequisites 05/06/08 (and
their chains) complete, against a disposable deployment; the recorded run
states the exact commit and the design choices (including whether the HA
topology was targeted). No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- **(a) All 2,500 finalize calls succeed** — any failure is a documented
  finding **and CORE-PERF-1 is recorded unmet** with a named remediation
  follow-up plan (assertive; no partial closure).
- **(b) Serving correctness:** a recorded random sample of objects across
  projects/versions serves **byte-correct** content (fetched bytes compared
  against the published fixtures).
- **(c) The versions API returns correct per-project groups** at that
  inventory (recorded responses checked against the provisioned state).
- **(d) Raw timings recorded** as observations (never SLA assertions);
  the environment, exact commit, and credential model in force named.

## Acceptance criteria

- [ ] **(a)** All 2,500 finalize calls succeed — **any failure is a
      documented finding and CORE-PERF-1 is recorded unmet** with a named
      remediation follow-up plan (assertive, no partial closure).
- [ ] **(b)** A recorded random sample of objects across projects/versions
      serves byte-correct content.
- [ ] **(c)** The versions API returns correct per-project groups at that
      inventory.
- [ ] **(d)** Raw timings recorded as observations (not SLA assertions);
      the environment, exact commit, and credential model in force named.
- [ ] The provisioning method (approval-model staff authorizations,
      bindings, cutover-pair publishes, explicit enablements) is recorded
      — no silent auto-enable shortcut.

## Validation evidence to attach on execution

The recorded provisioning method and environment; the 2,500-finalize outcome
record (with any finding and the named remediation follow-up plan); the
serving-correctness sample records; the versions-API responses; the raw
timings; the teardown note.
