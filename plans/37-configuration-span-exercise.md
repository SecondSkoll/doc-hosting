# Plan 37 — Configuration-span exercise (30-minute gate)

## Status

Proposed — not implemented. Aligned with
[D5](decisions/D5-rapid-serving-latency-target.md) (DECIDED — not
implemented, amended per the updated-requirements precedence — revision
pending owner approval).

**Plan type:** Validation. **Lineage:** new plan created in the
updated-requirements replan (CORE-PERF-3's span had no measurement artifact).

## Traceability

**Requirements (updated):** CORE-PERF-3 ("A maintainer can set up and
configure a new version of an existing project to be served within 30
minutes of a successful build" — including the maintainer configuration
steps per the §0.2 owner clarification).

**Register:** A10 (the 30-minute span, owner-approved as human-inclusive per
§0.2). **Legacy IDs:** none (the old basis — a deleted working-tree file,
state at git `133a78f` — had no configuration-span measurement; the old
plan 25 measured only D5's old finalize→visible interval).

## Background & evidence

- CORE-PERF-3 (verbatim, `updated-requirements.md:59`): "A maintainer can
  set up and configure a new version of an existing project to be served
  within 30 minutes of a successful build."
- **The owner-approved clarification (§0.2):** the separate 30-minute
  journey **includes maintainer configuration** — the clock runs from
  successful build to configured-and-served, with the human touchpoints
  (new-line enablement, mapping/alias where needed, designation where
  needed) inside the interval. D5-as-amended records this verbatim; its
  named human touchpoints (enabling a new line; resolving a schema
  conflict; approving a source-mismatch replacement; confirming
  numeric-alias effects; supplying safe aliases; re-approving a stream)
  are the steps the human-inclusive scenario times.

## Decision gates

[D5](decisions/D5-rapid-serving-latency-target.md) as amended — the
30-minute configuration journey is **owner-authorized requirement detail,
not an invention**; it **supersedes the blanket target deferral for this
bound**. **Design gates (G8-class, open): the environment, the documented
procedure being timed, and the pass percentile/sample size — recorded
before the exercise.**

## Goal & bounded outcome

A **timed, recorded exercise** of the requirement's scenario — **including
the maintainer configuration steps** (§0.2). Two scenarios are timed:

- **(a) The zero-touch in-stream successor:** automation publishes; no
  human step — expected far under the bound (D2 rule 3's approved-stream
  succession; [16](16-superseded-version-auto-disable.md)'s auto-enable).
- **(b) The human-inclusive new-line scenario:** a maintainer follows the
  documented procedure (mapping/alias where needed
  ([05](05-branch-tag-version-mapping.md)), explicit enablement
  ([01](01-serving-publication-gating-and-version-enablement.md)),
  designation where needed
  ([09](09-default-version-marker-redirects-and-root-redirect.md))) while
  the clock runs from successful build to configured-and-served.

## Scope

1. The recorded design gates: the environment, the documented procedure
   being timed (scenario (b)'s exact steps), and the pass
   percentile/sample size — recorded before the exercise.
2. The two timed scenarios above, each measured end-to-end from the
   successful build (the same build-ready signal
   [14](14-publish-triggers-on-merge-and-tag.md) records) to
   configured-and-served, with the human steps inside scenario (b)'s
   interval.
3. Record raw measurements and the pass evaluation; on failure, the
   D5-as-amended routing (below).

## Non-goals

- Measuring the **15-minute build-ready → served interval** —
  [36](36-build-ready-to-publicly-served-benchmark.md)'s (a different
  interval with a different boundary).
- Any product change (the exercise times the documented procedure; findings
  route to follow-ups, never in-flight fixes).

## Proposed approach

Record the design gates; execute scenario (a) as an ordinary in-stream
successor publish (no human step; the timing is the automation's own); execute
scenario (b) with an operator following the recorded procedure while the
clock runs; record both intervals end-to-end; evaluate the pass criterion;
route failures per D5-as-amended.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** D5, 01, 04, 05, 09, 14, 16 — the human-inclusive journey's boundary (every timed step has a named owner: the enablement, admission, mapping, and designation surfaces) plus scenario (a)'s machinery: 16's approved-stream auto-enable and 14's automatic publishing with its build-ready signal.
- Ordering note: prerequisites D5/05/04/01/09/14/16 complete first (14's
  chain includes 08, so the exercise necessarily runs post-cutover — under
  the cutover pair); the recorded run states the exact commit and the
  design-gate values. No coupled-landing mechanism of any kind exists (the
  [README](README.md) ordering contract).
- Coordination (soft): [36](36-build-ready-to-publicly-served-benchmark.md)
  (may share the environment topology — noted, not required; the two
  intervals and gates stay separate).

## Affected components

None in the repository (the timed procedure uses the landed surfaces; any
timing tooling is execution-time utility work, recorded); the disposable
deployment (evidence).

## Data model change & development-reset expectation

N/A — no schema change; the exercise targets disposable development
infrastructure.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The exercise publishes to a disposable deployment with the credential gate
  in force; no secrets in recorded evidence.
- The human steps are performed by authorized identities exactly as the
  timed procedure records (staff/maintainer per each step's tier) — the
  exercise changes no authorization.

## Rollback

Tear down the disposable environment (manual, documented); remove any
temporary timing tooling. No product impact.

## Testing plan

**Ordering note:** the exercise runs after its prerequisites
(D5/05/04/01/09/14/16 and their chains) complete, against the recorded
design-gate environment (the exercise necessarily runs post-cutover
under the cutover pair — 14's chain includes 08); the recorded run
states the exact commit. No coupled-landing mechanism of any
kind exists (the [README](README.md) ordering contract).

- **Scenario (a) — zero-touch in-stream successor:** timed end-to-end
  (build-ready → configured-and-served with no human step); expected far
  under the bound; recorded.
- **Scenario (b) — human-inclusive new-line:** the maintainer follows the
  recorded procedure while the clock runs from successful build to
  configured-and-served; every human step inside the interval is named and
  owned (mapping/alias where needed; explicit enablement; designation
  where needed); recorded.
- Both scenarios measured end-to-end with the environment, exact commit,
  and credential model recorded; the pass evaluation against the recorded
  percentile.
- **On failure:** documented findings + a **named remediation follow-up
  plan** (e.g., a configuration-UX streamlining plan) + **CORE-PERF-3
  recorded unmet** — never closed on raw timings alone.

## Acceptance criteria

- [ ] Both scenarios are measured end-to-end with the environment, exact
      commit, and credential model recorded (scenario (b)'s human steps
      inside the interval, each named and owned).
- [ ] **Pass = measured ≤ 30 minutes for each scenario** at the recorded
      percentile — the evaluation is recorded, with the raw measurements
      attached.
- [ ] **On failure:** documented findings + a **named remediation follow-up
      plan** (e.g., a configuration-UX streamlining plan) + **CORE-PERF-3
      recorded unmet** — never closed on raw timings alone
      (D5-as-amended).
- [ ] The run configuration (design-gate values, procedure, sample) is
      stated in the results; no product behavior changed.

## Validation evidence to attach on execution

D5's amended resolution (linked — the human-inclusive journey verbatim);
the recorded design-gate values; both scenarios' raw measurements and the
pass evaluation; on failure, the findings and the named remediation
follow-up plan.
