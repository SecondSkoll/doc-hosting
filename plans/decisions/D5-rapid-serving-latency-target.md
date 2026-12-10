# D5 — "Rapid" serving: measurable latency target

## Status

DECIDED — not implemented (measurement-first policy; numerical target
deliberately deferred — see Resolution).

## Context & evidence

The assessment (PB-3) rates "Rapid serving of new builds" as "Unverified;
consistency risk": "there is no measured publish-to-visible latency or
cache-freshness target" (uploads write URL-shaped keys that serving reads
directly — [`services.py:303–314`](../../doc_hosting/registry/services.py)
`_publication_key_prefix`; presigned URLs issued in
[`begin_upload`](../../doc_hosting/registry/services.py) at `:389–399`;
serving reads at [`server.py:323–337`](../../doc_hosting/server.py)). The
assessment's *Limitations* records: "Product decisions are still needed for …
what 'rapid' means in measurable terms," and no latency benchmark was run.

Plan [`02`](../02-atomic-publication-content-switch.md) fixes the *consistency*
half of PB-3; this record defines the *measurability* half so that plan
[`25`](../25-latency-benchmark.md) can benchmark against a concrete target
instead of an adjective.

## Owner

Michael P

## Options

Historical assessment-derived options — the selection is recorded by the
markers below and the Resolution. No number is proposed here — inventing one
would pre-empt the owner:

1. **Publish-to-visible latency target** — a bound on the time from a
   successful `finalize` call to the new build being servable at its URLs (the
   owner states the metric: threshold, percentile, and environment).
   **Chosen.**
2. **Cache-freshness target** — a bound on how long a previously served
   response may remain stale after a publish (interacts with any serving
   cache; today only the in-process redirect cache exists —
   `DEFAULT_REDIRECT_CACHE_TTL_SECONDS = 30.0`,
   [`services.py:67`](../../doc_hosting/registry/services.py)).
   **Superseded by the resolution.**
3. **Both**, with a defined measurement methodology (workload, object sizes,
   environment) that plan 25 must reproduce. **Superseded by the
   resolution.**

## Required output

A written statement of: (a) the chosen metric(s) with their threshold(s) or
percentile(s); (b) the measurement environment plan 25 must benchmark in;
(c) pass/fail criteria for the benchmark report.

## Blocks

Original decision dependencies; plan alignment was applied in the
plans-alignment update (see each plan's *Decision gates*).

- [`25`](../25-latency-benchmark.md) — publish-to-visible latency benchmark
  (original decision dependency; alignment applied).

## Resolution

Approved product decisions; the approved behavior is future policy, not a
description of current implementation.

**(a) Metric.** **Finalize → public availability**: the time from a
successful `finalize` call to the new build being servable at its URLs,
excluding CI docs-build time and human waiting time. The metric's numerical
threshold(s) and percentile(s) are deliberately deferred — see (b).

**(b) Measurement environment.** Deliberately deferred by the owner:
numerical thresholds, percentiles, measurement environment, and pass/fail
criteria are **not set** — **"measure first, set target later."** This
measurement-first policy **supersedes this record's original
required-output demand** for concrete thresholds and pass/fail criteria, by
explicit owner decision. **Do not read any number as approved, and do not
treat plan [`25`](../25-latency-benchmark.md)'s target gate as satisfied.**
Plan 25 is reframed as **measure-and-report, no target gate**; its
workload/environment are engineering proposals for owner review; targets
will be set later from the evidence.

**(c) Pass/fail criteria.** Deliberately deferred with (b): none are set
now; they will be defined from the measurement evidence.

**Workflow requirement (the other half of "rapid").** CI is
**set-and-forget** — one-time-established secrets + GitHub Actions.
**Routine valid CI publishes are automatic**: after a push, a publish that
is an accepted ref, from a matching source, and an in-stream successor in
an approved line requires no human action. Expected routine human
touchpoints remain where policy requires them (**non-exhaustive**):
enabling a **new line** (first publish of a new major stream or new label);
resolving a **schema conflict**; approving a **source-mismatch
replacement**; confirming **numeric-alias effects** on public versions;
supplying **safe aliases** for unsafe source names; **re-approving a
stream** after a manual shutdown. Nothing here forbids manual
configuration — it defines what must not require it.

### Followups (out of scope for this record's update)

- Plan [`25`](../25-latency-benchmark.md) alignment (evidence-gathering
  scope) — **completed in the plans-alignment update** (plan 25 reframed
  measure-and-report, no target gate). This record does not declare any plan
  unblocked.
- Stale `OPEN`/`blocked-until-resolved` references in
  [`README.md`](../README.md) and
  [`000-traceability-index.md`](../000-traceability-index.md) — **corrected in
  the plans-alignment update.**
- Deferred intentionally: thresholds, percentiles, environment, pass/fail.
