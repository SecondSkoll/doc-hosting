# Plan 36 — Build-ready → publicly-served benchmark (15-minute gate)

## Status

Proposed — not implemented. Aligned with
[D5](decisions/D5-rapid-serving-latency-target.md) (DECIDED — not
implemented, amended per the updated-requirements precedence — revision
pending owner approval).

**Plan type:** Validation. **Lineage:** formerly plan 25 (renumbered and
**reframed** in the updated-requirements replan: the measure-and-report
posture is superseded for this interval by the owner-approved 15-minute
gate — D5-as-amended records the authorized bound).

## Traceability

**Requirements (updated):** CORE-PERF-2 ("Project builds are picked up and
processed within 15 minutes" — the owner-approved interval: **build ready →
publicly served**).

**Register:** A6 (the 15-minute bound, owner-approved per §0.2).
**Legacy IDs:** VG-6, PB-3 (latency half) — historical cross-reference
only (the old assessment basis is a deleted working-tree file; state at git
`133a78f`).

## Background & evidence

- **The owner-approved interval (§0.2, recorded verbatim in D5-as-amended):**
  **the 15-minute interval = "build ready → publicly served"** — the clock
  starts when the successful documentation build is available to the
  publishing process, and the interval **includes pickup/queue, upload,
  processing, and public availability**. **"Successful build available" is
  never read as begin-accepted** — pickup/queue is inside the interval.
- The sub-intervals recorded for diagnosis: build-ready → publish begin
  (pickup/queue), begin → upload complete (upload), finalize/processing
  (verification + membership + pointer flip), → publicly served
  (availability).
- [14](14-publish-triggers-on-merge-and-tag.md)'s **interval hook** records
  exactly these timestamps on every triggered publish (build-ready event —
  CI-side; begin accepted; upload complete; finalize success; first
  servable) — **this benchmark cannot measure the approved interval
  without it** (hard dependency).
- Observed context (the consistency half): uploads write URL-shaped keys
  that serving reads directly today
  ([`services.py:303–312`](../doc_hosting/registry/services.py);
  [`server.py:323–337`](../doc_hosting/server.py)) until
  [02](02-atomic-publication-content-switch.md) lands its pointer model.

## Decision gates

[D5](decisions/D5-rapid-serving-latency-target.md) as amended — the
15-minute interval is **owner-authorized requirement detail, not an
invention**; it **supersedes the blanket target deferral for this bound**
(D5's measurement-first policy governs all *other* tuning). **Design gates
(G8-class, open): the environment, the workload, and the pass
percentile/sample size — recorded before the exercise** (the raw sample is
recorded in full; the gate's pass criterion is measured against them).

## Goal & bounded outcome

A recorded benchmark of the **owner-approved 15-minute interval** over the
defined environment/workload (design gates recorded): measures **build
ready → publicly served** with the recorded sub-intervals — build-ready →
publish begin (**pickup/queue**, from the CI-side build/run timestamps the
[14](14-publish-triggers-on-merge-and-tag.md) hook records), begin → upload
complete (**upload**), finalize/processing, → first servable
(**availability**) — over the recorded sample. **"Build ready" is never
equated with begin-accepted.** **Pass = measured ≤ 15 minutes at the
recorded percentile.**

## Scope

1. Define the measurement workload/environment as **design gates recorded
   before the exercise** (object sizes, deployment topology, concurrency,
   sample size, pass percentile) — the recorded values are the exercise's
   contract. **Workload class (fixed, adversarial finding 7): the sample
   contains only automation-eligible publishes** — already-enabled
   same-version replacements, plus approved-stream successors (D2 rule
   3's auto-enabling in-stream publishes; 16 is a declared prerequisite,
   so the successor class is measurable) — so **no human step (no
   enablement decision) can fall inside the 15-minute interval**; a workload that
   would stop at finalize, or include a human enable, is excluded by the
   recorded workload definition itself.
2. Measure the approved interval over the recorded sample, using the
   [14](14-publish-triggers-on-merge-and-tag.md) hook's timestamps and the
   **"publicly served" observation point (fixed): an external probe of the
   public URL** — each sample's interval ends at the **first successful
   fetch of the served content from outside the service** (the recorded
   probe defines "publicly available"; the server's internal finalize
   timestamp alone never ends the interval), with the four sub-intervals
   recorded for diagnosis.
3. Record raw measurements and distribution summaries; evaluate the pass
   criterion against the recorded percentile.
4. **On failure:** documented findings + a **named remediation follow-up
   plan** (e.g., a serving-latency optimization plan) + **CORE-PERF-2
   recorded unmet** — never closed on raw timings alone
   (D5-as-amended's routing rule).
5. Observed pathologies are recorded findings with proposed follow-ups —
   this plan measures; it does not optimize.

## Non-goals

- Measuring or gating the separate **30-minute configuration journey** —
  [37](37-configuration-span-exercise.md)'s (M5; a different interval with
  a different boundary).
- Making serving faster (any optimization is a separate, named follow-up
  plan informed by the results).
- The consistency half of PB-3 — [02](02-atomic-publication-content-switch.md)'s
  own acceptance, **landed via 16's chain before this benchmark runs**
  (16 → 09 → 04 → 02): the recorded benchmark environment is the
  pointer-model state (no other variant exists at this plan's execution).

## Proposed approach

A repeatable measurement procedure against a disposable deployment,
consuming the [14](14-publish-triggers-on-merge-and-tag.md) hook's recorded
timestamps over the recorded sample; the pass/fail evaluation against the
recorded gate; the findings/follow-up routing on failure per D5-as-amended.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** D5, 14, 16 — the owner-approved interval; the build-ready/begin timestamp hook it cannot measure without; and 16's approved-stream auto-enable machinery (the workload's successor class exercises it — the successor sample is measurable only after 16 lands; already-enabled replacements alone also satisfy the interval requirement).
- Ordering note: prerequisites D5/14/16 complete first (14's chain includes
  [08](08-minimal-publish-credential-cutover.md), so the sample publishes
  under the cutover pair); the recorded run states the exact commit and
  the design-gate values. [02](02-atomic-publication-content-switch.md)'s
  pointer model is the in-force environment (landed via 16's chain); no
  "01's-model-alone" variant exists at this plan's execution. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering
  contract).
- Coordination (soft): [33](33-juju-integration-validation.md)/[31](31-ingress-and-cdn-validation.md)
  (may share the environment topology — noted, not required).

## Affected components

None in the repository (benchmark tooling may be added as a test/utility
script at execution time — that addition is in this plan's implementation
scope, not the product's serving path); the disposable deployment
(evidence).

## Data model change & development-reset expectation

N/A — no schema change; measurements target disposable development
infrastructure.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The benchmark publishes to a disposable deployment with the credential
  gate in force; no secrets in recorded results.
- Workload generation must not degrade into an accidental load test of shared
  infrastructure — **the recorded workload/environment design gates** bound
  it; disposable-only.

## Rollback

Tear down the disposable environment (manual, documented); remove any
temporary benchmark script. No product impact.

## Testing plan

**Ordering note:** the benchmark *is* the test; it runs after prerequisites
D5/14/16 complete first (the hook exists; the cutover pair in force via
14's chain), against the recorded design-gate environment. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- The benchmark ran in the recorded design-gate environment, measuring
  **build ready → publicly served** with the four recorded sub-intervals
  (build-ready → begin; begin → upload complete; finalize/processing; →
  first servable) over the recorded sample — **build-ready never equated
  with begin-accepted** (verified: the recorded samples show the pickup/
  queue sub-interval measured inside the interval) — **against the
  pointer-model environment ([02](02-atomic-publication-content-switch.md),
  landed via 16's chain: no other variant exists at this plan's
  execution)**.
- Raw measurements and distribution summaries are attached, evaluated
  against the recorded percentile's pass criterion.
- **On failure:** the documented findings + the named remediation follow-up
  plan + **CORE-PERF-2 recorded unmet** (never closed on raw timings
  alone).
- No product behavior changed.

## Acceptance criteria

- [ ] The benchmark ran in the recorded design-gate environment, measuring
      the **complete owner-approved interval** (build ready → publicly
      served — pickup/queue, upload, processing, availability all inside
      it) over the recorded sample, with the sub-intervals recorded.
- [ ] **Pass = measured ≤ 15 minutes at the recorded percentile** — the
      evaluation is recorded, with the raw measurements attached.
- [ ] **On failure:** documented findings + a **named remediation
      follow-up plan** + **CORE-PERF-2 recorded unmet** — never closed on
      raw timings alone (D5-as-amended's routing rule).
- [ ] The run configuration (environment, workload, sample, percentile,
      exact commit, credential model in force, and
      [02](02-atomic-publication-content-switch.md) **landed via 16's
      chain** — the recorded pointer-model environment) is stated
      in the results.
- [ ] No product behavior changed.

## Validation evidence to attach on execution

D5's amended resolution (linked — the owner-approved interval verbatim);
the recorded design-gate values; the benchmark procedure/script reference;
raw measurements, distribution summaries, and the pass/fail evaluation; on
failure, the findings and the named remediation follow-up plan.
