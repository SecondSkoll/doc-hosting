# D5 — "Rapid" serving: measurable latency target

## Status

DECIDED — not implemented (amended per the updated-requirements precedence —
revision pending owner approval; the two owner-authorized bounds below
supersede the blanket numerical-target deferral **for exactly those two
bounds** — measurement-first remains the method for all other tuning).

**Revision banner (§4.3):** Revision proposed per the updated-requirements
precedence — pending owner approval. The amendments below record the
owner-authorized interval definitions (§0.2) requirement-conforming; owner
ratification gates **execution** of the dependent plans (14, 36, 37), never
their drafting or sequencing.
**Register:** A6 (the 15-minute bound), A10 (the 30-minute span).

## Context & evidence

The old assessment (PB-3) rates "Rapid serving of new builds" as "Unverified;
consistency risk": "there is no measured publish-to-visible latency or
cache-freshness target" (uploads write URL-shaped keys that serving reads
directly — [`services.py:303–314`](../../doc_hosting/registry/services.py)
`_publication_key_prefix`; presigned URLs issued in
[`begin_upload`](../../doc_hosting/registry/services.py) at `:389–399`;
serving reads at [`server.py:323–337`](../../doc_hosting/server.py)). The
old assessment's *Limitations* records: "Product decisions are still needed
for … what 'rapid' means in measurable terms," and no latency benchmark was
run.

Plan [02](../02-atomic-publication-content-switch.md) fixes the *consistency*
half of PB-3; this record defines the *measurability* half so that plans
[36](../36-build-ready-to-publicly-served-benchmark.md) (the 15-minute
benchmark) and [37](../37-configuration-span-exercise.md) (the 30-minute
exercise) can gate against a concrete, owner-authorized interval instead of
an adjective.

**The owner-approved clarification this amendment records (§0.2, binding):**
the 15-minute interval and the 30-minute journey's boundaries are
owner-authorized requirement detail — CORE-PERF-2/3's bounds — recorded
verbatim below; they are **not inventions**.

## Owner

Michael P

## Options

Historical assessment-derived options — the selection is recorded by the
markers below and the Resolution. No number is proposed here beyond the
owner-authorized bounds — inventing one would pre-empt the owner:

1. **Publish-to-visible latency target** — a bound on the time from a
   successful `finalize` call to the new build being servable at its URLs (the
   owner states the metric: threshold, percentile, and environment).
   **Chosen** (as the original finalize→public-availability metric, now a
   **sub-interval** of the amended owner-approved interval below).
2. **Cache-freshness target** — a bound on how long a previously served
   response may remain stale after a publish (interacts with any serving
   cache; today only the in-process redirect cache exists —
   `DEFAULT_REDIRECT_CACHE_TTL_SECONDS = 30.0`,
   [`services.py:67`](../../doc_hosting/registry/services.py)).
   **Superseded by the resolution.**
3. **Both**, with a defined measurement methodology (workload, object sizes,
   environment) that plan 36 must reproduce. **Superseded by the resolution
   (subsumed: the amended interval's sub-intervals carry the methodology).**

## Required output

A written statement of: (a) the chosen metric(s) with their threshold(s) or
percentile(s); (b) the measurement environment plan 36 must benchmark in;
(c) pass/fail criteria for the benchmark report.

## Blocks

Original decision dependencies; the updated-requirements replan renumbered
and extended them per the amendment (see each plan's *Decision gates*).

- [36](../36-build-ready-to-publicly-served-benchmark.md) — the 15-minute
  gated benchmark (original decision dependency; renumbered from old plan
  25 and reframed per the owner-approved interval).
- Additionally consumed by [37](../37-configuration-span-exercise.md) (the
  30-minute journey's recorded boundary) and
  [14](../14-publish-triggers-on-merge-and-tag.md) (the build-ready
  timestamp hook).

## Resolution

Approved product decisions; the approved behavior is future policy, not a
description of current implementation.

**(a) Metric (amended — the owner-approved interval, recorded verbatim).**
**The 15-minute interval = "build ready → publicly served":** the clock
starts when the successful documentation build is available to the
publishing process, and the interval **includes pickup/queue, upload,
processing, and public availability** (§0.2). Sub-intervals recorded for
diagnosis: build-ready → publish begin (**pickup/queue**), begin → upload
complete (**upload**), finalize/processing (**verification + membership +
pointer flip**), → publicly served (**availability**). **"Successful build
available" is never read as begin-accepted** — pickup/queue is inside the
interval. **Pass = measured ≤ 15 minutes** (percentile/sample a plan-36
design gate).

The original finalize→public-availability metric survives as the
finalize/processing + availability **sub-intervals** of the approved
interval.

**(b) The separate 30-minute journey (amended — recorded per §0.2).** The
**30-minute journey** (CORE-PERF-3): a maintainer sets up and configures a
new version of an existing project to be served **within 30 minutes of a
successful build, including the maintainer configuration steps** — gated by
[37](../37-configuration-span-exercise.md).

**Precedence note (amended):** these two targets are **owner-authorized
requirement detail, not inventions**; they **supersede the blanket target
deferral for these two bounds**. **Measurement-first remains the method**
for all other tuning (thresholds, percentiles, environments for any other
metric stay deferred); **a gate failure routes to a named remediation
follow-up plan and the requirement is recorded unmet — never closed on raw
timings.** The measurement environment for the two gated exercises is a
plan-36/37 **design gate** recorded before each exercise.

**(c) Pass/fail criteria.** For the two owner-authorized bounds: **pass =
measured ≤ the bound at the recorded percentile** (15 minutes — plan 36;
30 minutes per scenario — plan 37); on failure, documented findings + a
named remediation follow-up plan + **the requirement recorded unmet**
(CORE-PERF-2/CORE-PERF-3 respectively). For every other tuning question the
measurement-first policy stands: no number is approved until measured.

**Workflow requirement (the other half of "rapid" — unchanged).** CI is
**set-and-forget** — one-time-established secrets + GitHub Actions.
**Routine valid CI publishes are automatic**: after a push, a publish that
is an accepted ref, from a matching source, and an in-stream successor in
an approved line requires no human action. Expected routine human
touchpoints remain where policy requires them (**non-exhaustive**):
enabling a **new line** (first publish of a new major stream or new label);
resolving a **schema conflict**; approving a **source-mismatch
replacement**; confirming **numeric-alias effects** on public versions;
supplying **safe aliases** for unsafe source names; **re-approving a
stream** after a manual shutdown. **These named human touchpoints are the
steps [37](../37-configuration-span-exercise.md) times** (inside the
30-minute journey, per §0.2). Nothing here forbids manual configuration —
it defines what must not require it.

### Followups (out of scope for this record's update)

- Plans [36](../36-build-ready-to-publicly-served-benchmark.md)/[37](../37-configuration-span-exercise.md)
  alignment (the gated benchmarks) and
  [14](../14-publish-triggers-on-merge-and-tag.md)'s timestamp hook —
  **performed by the updated-requirements replan** (each plan's *Decision
  gates* consume this record as amended). This record does not declare any
  plan unblocked.
- Owner ratification of this amendment (the §4.3 banner) gates execution of
  the dependent plans — never their drafting or sequencing.
- Deferred intentionally: thresholds, percentiles, environments, and
  pass/fail criteria for **any metric other than the two owner-authorized
  bounds**.
