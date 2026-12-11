# Plan 21 — Maintainer failure notifications

## Status

Proposed — not implemented. Aligned with
[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)
(DECIDED — not implemented, amended per the updated-requirements precedence —
revision pending owner approval).

**Plan type:** Engineering. **Lineage:** new plan created in the
updated-requirements replan (HV-REL-2 was unowned; the recipient contract is
the owner-authorized §0.3 ruling).

## Traceability

**Requirements (updated):** HV-REL-2 ("A maintainer of a project receives a
notification if an update for a project they maintain has failed").

**Register:** A11 (the notification half — the owner-authorized contract).
**Legacy IDs:** none (the old basis — a deleted working-tree file, state at
git `133a78f` — had no notification planning; D6's deferred
"flag-notification surfacing" is consumed here as the baseline flag
surface, additive to channel delivery).

## Background & evidence

- HV-REL-2 (verbatim, `updated-requirements.md:106`): "A maintainer of a
  project receives a notification if an update for a project they maintain
  has failed" — no planned artifact existed; publish failures are audited
  but no maintainer-facing notification surface does.
- **The owner-authorized notification contract (recorded exactly):** a
  single, deployment-configured Mattermost channel carries all maintainer
  failure notifications; maintainers may register a Mattermost username to
  be directly pinged in that channel when a failure occurs. No per-project
  URL or override exists (D6's amended clause records the ruling verbatim;
  this plan implements it exactly and invents nothing beyond it).

## Decision gates

[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md) as
amended — its new notification clause (the §0.3 owner ruling) fixes the
recipient contract this plan delivers: **one deployment-configured
Mattermost channel** (its webhook is deployment configuration, never
committed); a **base channel notification always** for an affected
project's failure; a **registered** maintainer directly @-mentioned in it;
**no per-project channel URL or override; no pings for unregistered
maintainers; no DMs; no email; registration optional, never required of all
maintainers**. This plan consumes the ruling and re-decides nothing.

## Goal & bounded outcome

When a publish/update for a project fails, the project's maintainers receive
a notification **per the owner-authorized contract (§0.3)**: a **base
notification always posts to the single configured channel**, and every
**registered** maintainer of the affected project is **directly @-mentioned**
in it.

**Delivery contract (exact):**

- **Channel:** **one deployment-configured Mattermost channel** (the
  webhook URI is a **Juju secret** referenced by a charm config key —
  never a plain config value, per `DESIGN.md:319–320`'s fact that plain
  Juju config values are visible to authorized Juju users; retrievable by
  the service at send time, never committed to the repository). **No
  per-project URL or override exists anywhere.**
- **Base notification:** posted for every covered failure, tagged with
  project + failure class + version + timestamps — whether or not any
  maintainer is registered.
- **Mentions:** the message @-mentions each **registered** maintainer of the
  affected project (username from [03](03-project-ownership-and-maintainer-model.md)'s
  profile field). Mention rendering is **sanitized**: stored usernames are
  validated so a value cannot ping groups (`@channel`, `@here`,
  `@all`) or inject markup — a nonconforming value is rejected at
  registration/edit and escaped at render time (the "escaped/safe
  mentions" tests).
- **Whole-message escaping (adversarial finding 8a):** **every dynamic
  field in the base notification is escaped at render time** — project
  label, failure-class text, version label, timestamps, and any recorded
  failure detail (including a recorded source ref, which is
  attacker-chosen: [04](04-versioning-schema-and-ordering.md) admits
  arbitrary refs) — so no field can introduce an `@`-mention, pings, or
  markup. The **only** @-mentions ever rendered are the validated
  registered-maintainer usernames from the profile field. A recorded
  source ref of, e.g., `@all` (or one containing markdown) renders as
  inert escaped text.
- **Registration/edit permission:** a maintainer registers/edits **their
  own** Mattermost username (self-service; audited); **staff may edit for
  recovery** (D6(c) override; audited). Registration is **optional and
  never required** of all maintainers; **no pings are claimed for
  unregistered maintainers; no DMs; no email.**
- **Failure behavior:** at-least-once delivery with bounded retries (backoff
  per design gate); a delivery failure is recorded as an audit event and
  surfaced as a flag (D6's "flag-notification surfacing" — additive, never
  a substitute for delivery); **default-channel absence/unavailability**
  (unconfigured or unreachable): notifications queue/bounded-retry, the
  absence is itself surfaced as an audit event + flag, and no delivery is
  claimed; **the configured webhook credential appears in no payload, log,
  API response, or admin display** — including on failure paths (negative
  test).
- **Baseline surfacing:** the failure flag is visible to the project's
  maintainers through [03](03-project-ownership-and-maintainer-model.md)'s
  authenticated maintainer surface (the maintainers' audit view,
  read-scoped to their own projects) — additive to channel delivery.

**Events (bounded list, all durable producer events consumed by this
plan):** finalize failure of a publication session ([02](02-atomic-publication-content-switch.md)'s
**durable** failure event — written **outside the rolled-back finalize
transaction** so it survives the rollback, 02's own acceptance); ①②③
prevent-and-flag rejection ([08](08-minimal-publish-credential-cutover.md)'s
**durable** rejection events — likewise written outside the rolled-back
transaction, 08's own acceptance); refresh-request `failed`/`expired`
transitions ([20](20-maintainer-refresh-retry-surface.md)'s durable
events); and **CI build failures** — the publish workflow reports a failed
build to the control plane (a bounded report endpoint authenticated with
the cutover pair, held by the same credential-bearing job; the durable
event is recorded on the report) so the most common "update has failed"
case has a real event producer. Every consumed event class has its
producer named; the producers' durability (surviving the rolled-back
transaction) is asserted in the producing plans' own acceptances.

## Scope

1. The channel-configuration surface: the webhook URI is stored as a
   **Juju secret** (referenced by a charm config key — plain Juju config
   values are visible to authorized Juju users, per
   `DESIGN.md:319–320`'s own fact, so the credential is never a plain
   config value), retrievable by the service at send time; never committed
   to the repository and never a plain config value. The configuration
   surface is **the deployment's Juju secret (operator-managed)** — no
   in-app mutation surface exists (an in-app surface cannot change
   Juju-level secrets anyway; the prior "admin/staff mutation surface" is
   removed accordingly — adversarial finding 8d).
2. The notification sender: the base-notification composer (project,
   failure class, version, timestamps), the registered-maintainer mention
   assembly (from [03](03-project-ownership-and-maintainer-model.md)'s
   profile field), the sanitization/escaping layer, the bounded-retry
   delivery with its audit events and surfaced flag, and the
   absent/unavailable-channel behavior.
3. The username registration/edit surface: self-service edit of one's own
   field (audited), staff recovery edit (audited), the validation rules
   (no group-ping values, no markup injection), and the fail-closed
   rejection of nonconforming values.
4. The failure flag surfaced through [03](03-project-ownership-and-maintainer-model.md)'s
   authenticated maintainer surface (the maintainers' read-scoped audit
   view) — the baseline surfacing, additive to channel delivery.
5. **The CI build-failure report endpoint and the workflow report step
   (standard review round 7, finding 2):** a bounded, pair-authenticated
   endpoint on the publish path's credential-bearing surface
   ([`doc_hosting/server.py`](../doc_hosting/server.py) gains the route; a
   forged report with the wrong binding is rejected 403) that records the
   durable build-failure event on the report; and a **bounded report step
   added to [`publish-docs.yaml`](../.github/workflows/publish-docs.yaml)'s
   existing credential-bearing job** (a step in the job the pair already
   authenticates — no new trigger, no new credential), so a failed build
   produces the durable event this plan's sender consumes.

## Non-goals

- Per-project notification URLs, overrides, or any maintainer-controlled
  outbound destination (eliminated by the §0.3 ruling — no such surface
  exists anywhere in this plan).
- DMs, email, or any second delivery channel.
- Requiring username registration of all maintainers (registration is
  optional; the base notification always posts).
- Admin (system-health) alerting — [28](28-admin-alerting-to-mattermost.md)'s
  (it **reuses this plan's approved channel infrastructure** with **distinct
  events and ownership** — hard edge, recorded there).
- The failure *events* themselves — their producers' own landings own
  them ([02](02-atomic-publication-content-switch.md)'s durable
  finalize-failure event,
  [08](08-minimal-publish-credential-cutover.md)'s durable ①②③ rejection
  events, [20](20-maintainer-refresh-retry-surface.md)'s refresh events,
  and this plan's own CI build-failure report endpoint); this plan
  consumes the durable events.

## Proposed approach

A sender service function consumes the bounded event list (poll or
event-driven per an engineering option recorded at review — the events are
durable either way), composes the base notification, resolves the affected
project's registered maintainers from [03](03-project-ownership-and-maintainer-model.md)'s
membership rows and profile fields, sanitizes and assembles the mentions,
and posts to the configured channel through the deployment-config webhook
with bounded retries; delivery failures and channel-absence surface as audit
events + the surfaced flag, and no credential is ever exposed on any
path. The registration/edit surface extends [03](03-project-ownership-and-maintainer-model.md)'s
account profile with self-service/staff-recovery edit rules and validation
(all inside the service functions, tier-enforced per
[07](07-operation-authorization-enforcement.md)'s table).

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 02, 03, 07, 08, 14, 20 — 02's durable finalize-failure event, 03's account profile and recipients, 07's tier for staff-side edits, 08's prevent-and-flag durable rejection events, 14's workflow shape (the CI-build-failure report rides the publish workflow it established), and 20's refresh durable events.
- Ordering note: prerequisites 02/03/07/08/14/20 complete first; this plan's
  tests inject failures rather than depend on any particular producer
  landing *after* it. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).
- Coordination (soft): [28](28-admin-alerting-to-mattermost.md)
  (**hard-depends on this plan**: it reuses this plan's approved channel
  mechanism for its distinct admin event classes — the edge is recorded
  there); [27](27-instrumentation-logs-metrics-health.md) (the failure flag
  may surface in its metrics — soft note, this plan's report is its own).

## Affected components

`doc_hosting/registry/services.py` (the sender, the sanitization/escaping
layer, the bounded-retry delivery, the registration/edit service functions
and tier checks, the CI build-failure report endpoint's service function),
`doc_hosting/registry/models.py` (delivery-retry bookkeeping and flag
state, additive), `doc_hosting/server.py` (the report endpoint's route)
and [03](03-project-ownership-and-maintainer-model.md)'s authenticated
maintainer surface (the failure-flag surface; the registration/edit
adapter), `.github/workflows/publish-docs.yaml` (the bounded build-failure
report step in the existing credential-bearing job — a workflow change
landed with this plan; no new trigger),
`charm/`-adjacent configuration (the channel webhook as a **Juju secret**
referenced by a charm config key — never a plain config value, never a
committed secret),
`tests/unit/`.

## Data model change & development-reset expectation

Schema change: the delivery-retry bookkeeping and the surfaced flag state
(additive); no credential material is ever stored (the webhook lives in
deployment configuration, retrieved at send time). Fresh state; no
backfill proposed or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- **No maintainer-controlled outbound URL exists anywhere** — the only
  delivery credential is the single admin-configured channel webhook
  (deployment configuration, never committed); the SSRF and
  credential-at-rest findings are eliminated by removal, not mitigation.
- **The webhook credential appears in no payload, log, API response, or
  admin display — including on failure paths** (negative test).
- Mention rendering is sanitized: stored usernames are validated at
  registration/edit (rejecting group-ping values — `@channel`, `@here`,
  `@all` — and markup injection) and escaped at render time; a
  nonconforming stored value is escaped, never executed.
- Registration/edit is tier-enforced (self-service for one's own field;
  staff recovery edit; audited); no identity can edit another maintainer's
  field.
- The webhook credential is stored as a **Juju secret** — never a plain
  config value, never committed, never rendered in any payload, log, API
  response, or admin display; no in-app webhook-mutation surface exists
  (the configuration surface is the deployment's Juju secret).
- At-least-once delivery with bounded retries; a delivery failure is
  audited and surfaced, never silently dropped and never claimed as
  delivered.

## Rollback

Plain revert + reset (additive). Channel delivery stops; the producers'
durable failure events and audits remain (they are their own plans'
outputs); the baseline flag surface disappears with this plan's revert. No
guard is removed — the registration surface's tier checks travel with their
own service functions per [07](07-operation-authorization-enforcement.md)'s
standing rule.

## Testing plan

**Ordering note (state-aware):** its tests inject failures (a test-double
endpoint records deliveries) and never depend on a later plan's landing; any
publication-path fixture is **state-aware
pre/post-[08](08-minimal-publish-credential-cutover.md)** with the recorded
run stating which credential model applied. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- Unit (**actual delivery**): an injected failed update (a finalize failure
  event) produces a **base channel notification** (recorded by a
  test-double endpoint) naming project + failure class + version +
  timestamps.
- Unit (**project isolation**): a registered maintainer of project A is
  @-mentioned on A's failure; a registered maintainer of project B is
  **not** mentioned on A's failure (the base notification still posts); a
  project with **no registered maintainers** still produces the base
  notification (always, whether or not anyone is registered).
- Unit (**sanitized mentions — the escaped/safe-mentions tests**): a stored
  username that would ping `@channel`/`@here`/`@all` or inject markup is
  rejected at registration/edit (fail-closed) and escaped at render time
  (the rendered message contains no ping-able group token and no injected
  markup); a conforming username renders as a direct @-mention.
- Unit (**registration/edit permission**): a maintainer can edit **their
  own** username (audited); cannot edit another maintainer's (rejected
  fail-closed); a staff recovery edit is audited; registration is never
  required (a maintainer with no username simply receives no mention).
- Unit (**delivery failure behavior**): a delivery failure → bounded
  retries (the recorded backoff) + an audit event + the surfaced flag; the
  failure logs contain **no channel credential** (negative test over
  payloads/logs/responses/admin display).
- Unit (**channel absence/unavailability**): with the webhook unconfigured
  or unreachable, notifications queue/bounded-retry, the absence surfaces
  as an audit event + flag, and no delivery is claimed.
- Unit (**event coverage**): each event class in the bounded list
  (finalize failure; ①②③ rejection; refresh `failed`/`expired`; the CI
  build-failure report) produces the base notification for the affected
  project.
- Unit (**the CI build-failure report**): a publish workflow whose build
  step fails reports the failure through the bounded report endpoint
  (authenticated with the pair held by the credential-bearing job); a
  forged report (wrong binding) is rejected 403; the durable event is
  recorded on the report and the notification follows.
- Unit: no in-app webhook-mutation surface exists (the configuration
  surface is the deployment's Juju secret; an in-app mutation attempt is
  rejected as an unknown route); the sender reads the secret at send time
  only.
- Unit (**whole-message escaping**): a publish whose recorded source ref
  is `@all` (or contains markdown) produces a base notification in which
  the ref appears **escaped as inert text** — no group ping, no markup
  injection; every dynamic field (project, failure class, version, any
  recorded ref) is escaped; the validated registered-username mentions
  are the only @-mentions rendered.
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] An injected failed update produces a **base channel notification**
      (test-double endpoint evidence) naming project + failure class +
      version + timestamps — posted **always**, with or without registered
      maintainers.
- [ ] **Project isolation:** registered maintainers of the affected project
      are @-mentioned; registered maintainers of other projects are not (the
      base notification still posts).
- [ ] **Sanitized mentions:** group-ping values and markup injection are
      rejected at registration/edit and escaped at render; no message can
      ping `@channel`/`@here`/`@all` or inject markup.
- [ ] **Whole-message escaping:** every dynamic field of the base
      notification (project, failure class, version, any recorded ref) is
      escaped at render — a recorded source ref of, e.g., `@all` (or one
      containing markdown) renders as inert escaped text; the validated
      registered-username mentions are the only @-mentions ever rendered.
- [ ] The webhook credential is stored as a **Juju secret** — never a
      plain config value, never committed, never rendered anywhere; no
      in-app webhook-mutation surface exists.
- [ ] **Registration/edit permission:** self-service own-field edit
      (audited); other-maintainer edit rejected fail-closed; staff recovery
      edit audited; registration optional and never required.
- [ ] **No per-project URL or override exists anywhere**; no DMs; no
      email; no pings for unregistered maintainers — verified by the
      surface's tests (no such field/endpoint exists).
- [ ] **Delivery failure behavior:** bounded retries + audit event +
      surfaced flag; channel absence/unavailability queues/bounded-retries
      with the absence surfaced and no delivery claimed; **no credential
      appears in any payload, log, API response, or admin display on any
      path** (negative test).
- [ ] The baseline failure flag is visible to the project's maintainers in
      the maintainers' read-scoped audit view on [03](03-project-ownership-and-maintainer-model.md)'s
      authenticated maintainer surface (additive to channel delivery).
- [ ] **The CI build-failure report produces the notification:** a failed
      build reported through the bounded, pair-authenticated report endpoint
      records the durable build-failure event and produces the base channel
      notification for the affected project; a **forged report** (wrong
      binding) is rejected 403 with no event recorded (negative test).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

D6's amended resolution (the notification clause, linked); the
test-double-endpoint delivery records (base notification, isolation cases,
sanitization cases); the delivery-failure and channel-absence runs with the
no-credential negative evidence; audit samples for registration/edit and
the Juju-secret configuration's read-path use; the CI build-failure
report's recorded negative (the forged-report 403).
