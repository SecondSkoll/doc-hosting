# Plan 28 — Admin alerting to Mattermost

## Status

Proposed — not implemented. Aligned with
[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)
(DECIDED — not implemented, amended per the updated-requirements precedence —
revision pending owner approval).

**Plan type:** Engineering + Operations. **Lineage:** new plan created in the
updated-requirements replan (CORE-REL-6 had no plan; the channel
infrastructure it reuses is [21](21-maintainer-failure-notifications.md)'s
— shared with distinct events and ownership per the §0.3 ruling).

## Traceability

**Requirements (updated):** CORE-REL-6 ("The system sends notifications to
Mattermost for visibility when something is broken, or it is not
available").

**Register:** A5 (the reliability cluster's alerting half).
**Legacy IDs:** none (the old basis — a deleted working-tree file, state at
git `133a78f` — had zero notification planning).

## Background & evidence

- CORE-REL-6 (verbatim, `updated-requirements.md:68`): "The system sends
  notifications to Mattermost for visibility when something is broken, or
  it is not available" — no planned artifact existed (grep over the old
  set: zero notification hits).
- The **owner-authorized notification contract (§0.3)** approves the
  single-configured-channel mechanism ([21](21-maintainer-failure-notifications.md)'s);
  this plan's admin alerts **share this approved infrastructure with
  distinct events and ownership** (system broken/unavailable → admins),
  never a second channel or a new credential.

## Decision gates

[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md) as
amended — its notification clause fixes the shared-channel ruling this plan
rides. **Design gate (G8, open) — the exact posting mechanism:**
health-check-driven notifier vs. the
[27](27-instrumentation-logs-metrics-health.md) collection side routing —
chosen before the exercise.

## Goal & bounded outcome

When the system is broken or unavailable, an **admin alert reaches a
Mattermost channel** (recorded proof). **Shared infrastructure, distinct
events/ownership (§0.3):** this plan **reuses the approved notification
infrastructure of [21](21-maintainer-failure-notifications.md)** (the
single deployment-configured Mattermost channel mechanism) for the
**distinct admin event classes** (system broken; system unavailable) with
**admin ownership** (admins receive these; maintainer pings are reserved
for [21](21-maintainer-failure-notifications.md)'s project-failure events).
The exact posting mechanism is a design gate (G8) chosen before the
exercise; the channel webhook remains deployment configuration, never
committed.

## Scope

1. The two admin event classes (**system broken**; **system unavailable**)
   detected from [27](27-instrumentation-logs-metrics-health.md)'s
   signals (the health endpoint's degraded state; the unavailability
   observation) and posted through the
   [21](21-maintainer-failure-notifications.md) channel mechanism, with
   **class/ownership labels** distinguishing them from the
   maintainer-failure notifications.
2. The recovery signal: a recorded all-clear/resolved post where the
   transport supports it.
3. Delivery-failure behavior recorded (bounded retries, surfaced, no
   credential exposure — the same negative posture as the shared
   infrastructure).
4. The operations note (configure → inject → verify → recover) executed
   verbatim.

## Non-goals

- A second channel, a second credential, or any maintainer-facing event
  class (those are [21](21-maintainer-failure-notifications.md)'s; the
  infrastructure is shared, the events are distinct).
- Any per-project alerting (admin events are system-scoped).
- An SLA on detection or delivery time (the mechanisms are recorded; no
  bound is asserted).

## Proposed approach

Record the G8 design-gate choice (posting mechanism) before the exercise;
wire the two admin event classes to the shared channel mechanism with
class/ownership labels; inject each event class against a disposable
deployment (a forced health failure; a stopped service) and record the
alerts; record the recovery all-clear where the transport supports it; run
the delivery-failure negative.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 21, 27 — the approved channel mechanism it reuses; the signals it alerts on.
- Ordering note: prerequisites 21/27 complete first; the exercise runs
  against a disposable deployment with a test channel, with the recorded
  runs stating the exact commit. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).
- Coordination (soft): none beyond the hard edges above.

## Affected components

`doc_hosting/` or the charm layer (the recorded posting mechanism),
`doc_hosting/registry/services.py` (the admin event-class composition reusing
[21](21-maintainer-failure-notifications.md)'s sender), the operations note
(documentation at execution), `tests/unit/` (event-class and
label assertions).

## Data model change & development-reset expectation

N/A — alerting emission only (any delivery bookkeeping is additive and
disposable); no credential material is stored (the webhook lives in
deployment configuration).

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The channel webhook remains deployment configuration, never committed,
  and appears in no payload, log, or admin display (the shared
  infrastructure's negative posture applies).
- Alerts carry system-scoped facts (event class, timestamps, health
  details) — no secrets, no served content.
- The events are distinguishable from the maintainer-failure notifications
  by their class/ownership labels (never conflated).

## Rollback

Plain revert + reset (additive). The shared infrastructure
([21](21-maintainer-failure-notifications.md)) is untouched by this plan's
revert; its own rollback rules govern it.

## Testing plan

**Ordering note:** the exercise runs against a disposable deployment with a
test channel at this plan's own landing (after prerequisites 21/27); the
recorded runs state the exact commit and the G8 design-gate choice. No coupled-landing mechanism of any kind exists (the
[README](README.md) ordering contract).

- Unit/exercise (**injected broken state**): a forced health failure
  produces a **recorded Mattermost alert in a test channel** (a
  test-double endpoint or the recorded test channel) carrying the
  system-broken class/ownership label.
- Unit/exercise (**injected unavailability**): the service stopped
  produces a recorded alert with the system-unavailable label.
- Exercise (**recovery**): recovery produces the recorded all-clear/resolved
  signal where the transport supports it.
- Exercise (**delivery failure**): a delivery failure produces bounded
  retries and the surfaced record — with **no credential exposure** on any
  path.
- Unit: the events are **distinguishable from
  [21](21-maintainer-failure-notifications.md)'s project-failure
  notifications** (class/ownership labels asserted).
- The operations note (configure → inject → verify → recover) is executed
  verbatim with outcomes recorded.
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] An **injected broken state** (forced health failure) produces a
      recorded Mattermost alert in a test channel, labeled with its
      admin event class.
- [ ] An **injected unavailability** (service stopped) produces a recorded
      alert with its label.
- [ ] Recovery produces the recorded all-clear/resolved signal where the
      transport supports it.
- [ ] Delivery failure behavior is recorded (bounded retries, surfaced, no
      credential exposure).
- [ ] The events are distinguishable from
      [21](21-maintainer-failure-notifications.md)'s project-failure
      notifications (class/ownership labels).
- [ ] The G8 design-gate choice is recorded before the exercise; the
      operations note is executed verbatim.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The G8 design-gate choice; the recorded alerts (broken/unavailable/all-clear)
from the test channel; the delivery-failure record; the label
distinguishability assertions; the executed operations note.
