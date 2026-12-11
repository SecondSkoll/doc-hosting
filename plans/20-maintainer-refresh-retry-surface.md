# Plan 20 — Maintainer refresh/retry surface

## Status

Proposed — not implemented.

**Plan type:** Engineering. **Lineage:** new plan created in the
updated-requirements replan (HV-REL-1 was unowned in the old set).

## Traceability

**Requirements (updated):** HV-REL-1 ("A maintainer can configure a version
to be "refreshed" or "retried" from the system itself").

**Register:** A11 (the refresh/retry half). **Legacy IDs:** none (the old
basis — a deleted working-tree file, state at git `133a78f` — had no
refresh/retry plan; D6's deferred "approval retry mechanics" was adjacent,
never this requirement).

## Background & evidence

- HV-REL-1 (verbatim, `updated-requirements.md:105`): "A maintainer can
  configure a version to be "refreshed" or "retried" from the system
  itself" — no planned artifact provided a maintainer-triggered
  refresh/retry surface; failed finalizes leave sessions pending and
  retryable until expiry ([`models.py:133`](../doc_hosting/registry/models.py)),
  service-internally only.
- The publication path's current primitives: `begin_upload`
  ([`services.py:315–407`](../doc_hosting/registry/services.py)), `finalize_upload`
  (`:477–574`), the ①②③ prevent-and-flag conditions (route-integrated at
  [08](08-minimal-publish-credential-cutover.md)), and the recorded source
  bindings ([05](05-branch-tag-version-mapping.md)).

## Decision gates

None. (Design gates: the refresh-request **TTL** is a design gate (G8-class,
open) recorded here; the **consumer shape is design gate G6,
resolved-specified** — the scheduled protected-ref polling consumer with the
poll/claim/consume contract and trusted-build split specified in this plan;
the control-plane-issued dispatch alternative is recorded as **rejected**:
it would add an external server-side GitHub credential.)

## Goal & bounded outcome

Two real, system-driven maintainer-authorized actions, each with an explicit
producer→consumer trust boundary, failure-path tests, and **durable failure
events this plan emits and [21](21-maintainer-failure-notifications.md)
consumes** (this plan asserts the events, never the notification):

**(a) Retry — re-drive finalize only (adversarial finding 12):**
`retry_upload_session` (maintainer/staff, [07](07-operation-authorization-enforcement.md)'s
tier, audited). The session must exist, be **pending and unexpired, and
its staged upload complete** (all manifest keys present in staging). The
action **re-drives finalize** when the blocking condition has cleared
(e.g., a ③ source-mismatch approval was recorded; the approval itself is
[07](07-operation-authorization-enforcement.md)-tier and never granted by
this surface). A session whose **staged upload is incomplete** is
rejected with a distinct, actionable error directing the maintainer to
**refresh (path (b))** — the system-driven rebuild that re-uploads through
the consumer contract (the original CI publisher has exited; no uploader
exists for a presigned-URL hand-back, so no re-issue happens). An
**expired** session is rejected with a distinct, actionable error ("start
a new publish") — no expiry extension, no rebuild claim, no new
credential. **Out of scope here:** a failed *build* (CI-side) and an
expired session — those take path (b).

**(b) Refresh — whole-version re-publish, system-driven:**
`request_refresh(project, version)` (maintainer/staff, audited) creates a
**refresh-request record** (server-issued request ID; deduplicated per
(project, version) while pending; TTL per design gate) with this exact
**poll/claim/consume state machine**:
`pending → claimed (lease) → consumed | failed(cause)`; `claimed → pending`
on **claim-lease expiry** (a stale claim never wedges a request);
`pending → expired` on TTL. Every transition appends an **auditable durable
event** (request ID, project, version, actor/consumer identity,
outcome/cause, timestamps) — these events are this plan's producer output;
[21](21-maintainer-failure-notifications.md) consumes them.

**Consumer (design gate G6, resolved-specified):** a **scheduled workflow in
the project's repository, on a protected ref within [14](14-publish-triggers-on-merge-and-tag.md)'s
boundary, holding the environment-scoped pair**, executing the exact
transitions. **Trusted script source (adversarial finding 12, round-2 F6):** the
publish job checks out **no project source**; its one allowed exception
is the **pinned publisher retrieval** — the consumer fetches the
doc-hosting repository's **source archive at a recorded immutable
commit** (the archive of the doc-hosting control repository, obtained
**via the repository API by the recorded source commit SHA — the git
object identity that is the retrieval/provenance key; never a
user-supplied artifact path or ad-hoc URL**), and runs `scripts/publish.py`
**from that recorded, verified source only**. The retrieval is allowed
only from the **doc-hosting control repository itself** (a fixed
control-repo allowlist — the consumer's recorded binding repository is
never a retrieval source). **Two distinct recorded values (standard
review round 8, finding 1 — never conflated):** **provenance** = the
recorded **source commit SHA** (the git object identity / API retrieval
key); **integrity** = a **separately recorded archive checksum**
(**SHA-256 of the fetched archive bytes**, recorded at pin time by a
trusted operator in the consumer's trusted configuration — a GitHub
server-generated tarball may recompress, so the fetched bytes are
verified against the checksum, **never against the commit SHA**). The
**digest check compares the SHA-256 of the fetched archive bytes against
the recorded archive checksum before execution** — if the bytes changed
(upstream regeneration, recompression, tampering), **verification fails
closed**, and a **re-pin requires a trusted operator to re-verify the
source commit and record the new archive checksum — there is no
automatic acceptance of changed bytes**. The recorded dependencies
compatibility is checked (the archive's `pyproject.toml` dependency set
against the consumer's Python environment; a mismatch fails closed with
cause). Downstream repositories hold no copy of `scripts/publish.py`; no
project-source checkout ever occurs in the credential-bearing job; **liveness (adversarial finding 12):** GitHub
disables scheduled workflows in repositories inactive for 60 days — the
plan's operations note documents the operator procedure (schedule
enablement check + re-arming, and the pending-age monitoring), and the
state machine's `expired`-transition durable event is the alerting
backstop that turns a dead schedule into a surfaced, actionable state
rather than silence: **poll** (authenticated with the binding CI secret — no new
credential) → **claim** (rejected 409 for claimed/expired/consumed
requests) → **trusted build** → **publish** → **consume** (outcome=success |
failed+cause; rejected 403 for a forged/mismatched binding or request ID,
409 for a state mismatch such as a duplicate or stale consume).
**Trusted-build contract (the credential split):** the consumer rebuilds
**only recorded source refs that lie inside [14](14-publish-triggers-on-merge-and-tag.md)'s
protected-ref boundary** — the source identity (repository +
branch-or-tag) comes from the control-plane's recorded binding
([05](05-branch-tag-version-mapping.md)'s single authoritative source
record), never from the request or the artifact. The **build job is
credential-free** (checks out the recorded bound ref and runs the docs
build — the same trust level as the ordinary protected publish workflow);
the **publish job is credential-bearing and checks out no project
source** (the pinned publisher retrieval of the trusted-script source is
its recorded exception)
— it receives the build artifact **by run ID via the API** (the same
handoff discipline as [42](42-pr-preview-publishing-and-serving.md)'s pinned
contract) and publishes an **ordinary same-source replacement** (D6: never
a ③ conflict). A recorded ref **outside** the protected boundary → the
consumer refuses (fail closed) and marks the request **failed** with
cause. A **failed build** → the request is marked **failed** with cause
(distinct from stale/pending: the state machine separates `failed`,
`pending`, `claimed`, `expired` — a crashed consumer run never marks
failure; its claim lease lapses and the request returns to `pending`). A
refresh of a **disabled** version re-publishes but **never enables** (D2
rule 1 untouched). The refresh request is **causally required** for this
path: the consumer acts only on pending server-issued requests (a publish
without a request is an ordinary publish, never marked as a refresh).

## Scope

1. `retry_upload_session` service function + thin adapter (the bounded
   re-drive-finalize action above), audited, tier-enforced inside the
   service function.
2. `request_refresh` service function + thin adapter: the refresh-request
   record with its server-issued ID, the deduplicated-while-pending rule,
   the TTL design gate, the exact poll/claim/consume state machine, and the
   durable transition events (this plan's producer output).
3. The API surface the scheduled consumer calls: poll (authenticated with
   the binding CI secret), claim (409 on claimed/expired/consumed), consume
   (success | failed+cause; 403 forged/mismatched binding or request ID;
   409 duplicate/stale consume).
4. The scheduled consumer workflow (in the project's repository, protected
   ref, environment-scoped pair) implementing the transitions and the
   trusted-build contract — including the credential-free build job and the
   by-run-ID artifact handoff — **and the pinned publisher retrieval: the
   doc-hosting source archive at a recorded immutable commit, fetched via
   the repository API by the **recorded source commit SHA** (control-repo
   allowlist; no user-supplied path), **integrity-verified by comparing
   the SHA-256 of the fetched archive bytes against a separately recorded
   archive checksum** (recorded at pin time — distinct from the commit
   SHA, which is the provenance/retrieval key), with the
   dependency-compatibility check** (the trusted-script contract; the
   pinned source already exists in the doc-hosting repository at every
   commit — no release pipeline is introduced).
5. **Consumer liveness + the operator procedure (adversarial finding 12):**
   the operations note documenting the scheduled-workflow enablement check
   (the 60-day-inactivity disablement risk and its re-arming step), the
   pending-age monitoring, and the expired-transition alerting backstop —
   an operator procedure executed and recorded at this plan's own landing.

## Non-goals

- The notification — [21](21-maintainer-failure-notifications.md)'s (this
  plan emits the durable events; it never asserts delivery).
- Granting or extending any approval (③ approvals are
  [07](07-operation-authorization-enforcement.md)'s action and tier; the
  retry surface only *re-drives* finalize once a recorded approval
  exists).
- Extending session expiry or issuing new credentials (an expired session
  is a distinct error; the consumer uses the existing binding CI secret).
- Enabling versions (D2 rule 1: a refresh of a disabled version
  re-publishes but never enables).

## Proposed approach

The retry action is a service function that **validates** the session
(it exists, is **pending and unexpired**, and its staged upload is
**complete**) and **re-drives `finalize_upload`** when its blocking
condition has cleared (the existing 409 paths at
`services.py:521–540` unchanged); an **incomplete** staged upload is
rejected with the distinct, actionable error directing the maintainer to
**refresh (path (b))** — **no presigned-URL re-issue exists** (no
uploader, no new credential; the original CI publisher has exited).
The refresh action is a
refresh-request record with the exact state machine above; the consumer is
a scheduled workflow (the project's own repository, protected ref,
environment-scoped pair per [14](14-publish-triggers-on-merge-and-tag.md)'s
boundary) whose build job is credential-free and whose publish job takes
the artifact by run ID — the same trust split as
[42](42-pr-preview-publishing-and-serving.md)'s pinned handoff, recorded
here as its own text (no dependency on 42's landing). Every state
transition appends the durable auditable event (this plan's producer
output); [21](21-maintainer-failure-notifications.md)'s hard edge consumes
them.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 05, 07, 14 — the source record; the tier; the protected-ref boundary its consumer runs inside.
- Ordering note: prerequisites 05/07/14 (and their chains, including
  [08](08-minimal-publish-credential-cutover.md)) complete first; this
  plan's consumer is exercised inside 14's proven boundary, never against a
  weaker one. No coupled-landing mechanism of any kind exists
  (the [README](README.md) ordering contract).
- Coordination (soft): [21](21-maintainer-failure-notifications.md)
  (**hard-depends on this plan**: it consumes this plan's durable
  `failed`/`expired` transition events — the edge is recorded there);
  [42](42-pr-preview-publishing-and-serving.md) shares the by-run-ID
  artifact-handoff discipline (recorded in each plan's own text; no edge
  either way).

## Affected components

`doc_hosting/registry/models.py` (the refresh-request record + its state
machine — **the retry is finalize-only and adds no session-resume or
retry schema**; it validates and re-drives the existing `UploadSession`),
`doc_hosting/registry/services.py`
(`retry_upload_session`, `request_refresh`, the poll/claim/consume state
transitions and their durable events, both tier checks),
`doc_hosting/server.py` (the consumer-facing API endpoints),
`doc_hosting/registry/admin.py`/dashboard (thin adapters),
`.github/workflows/` (the scheduled consumer workflow — the project's
repository-side shape; execution-time workflow work),
`tests/unit/` (retry, refresh, state machine, failure paths).

## Data model change & development-reset expectation

Schema change: the refresh-request record (server-issued ID, project,
version, state, lease/TTL timestamps, consumer identity, cause) and its
durable transition events. **The retry adds no schema** (finalize-only:
it validates and re-drives the existing `UploadSession`/`Publication`
records). Additive on fresh state; no backfill proposed or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Fail closed on both actions: an expired session is rejected with the
  distinct error; a claimed/expired/consumed request rejects the claim with
  409; a forged/mismatched binding or request ID rejects with 403; a
  non-maintainer identity is rejected fail-closed (the M8 tier inside the
  service functions).
- **The trusted-build contract keeps untrusted source code out of the
  credential-bearing job:** the build job is credential-free and rebuilds
  only recorded in-boundary refs; the publish job takes the artifact by run
  ID and checks out no project source (the pinned publisher retrieval is
  its recorded exception); a recorded ref outside the protected
  boundary fails closed (the request is marked `failed` with cause).
- The consumer holds no new credential (the binding CI secret authenticates
  poll/claim/consume; the environment-scoped pair publishes).
- Every mutation and transition is audited with actor/consumer attribution;
  no secrets in payloads or events.
- A refresh of a disabled version never enables it; the ①②③ matrix and
  credential gates hold on every retried/refreshed publish exactly as for
  an ordinary publish.

## Rollback

Plain revert + reset (additive; no guard installed). The existing session
lifecycle and publication path are unchanged when the capability is absent.

## Testing plan

**Ordering note (state-aware):** the end-to-end refresh exercise publishes
through the actual service inside [14](14-publish-triggers-on-merge-and-tag.md)'s
proven boundary under the cutover pair; the recorded run states the exact
commit. No coupled-landing mechanism of any kind exists (the
[README](README.md) ordering contract).

- Unit (**retry — path (a), re-drive finalize only**): a session whose
  staged upload is complete but whose finalize was ③-blocked → the
  approval is recorded (a [07](07-operation-authorization-enforcement.md)-tier
  action) → retry re-drives finalize → it succeeds (serves after
  enablement where required); a session whose **staged upload is
  incomplete** → retry is rejected with the distinct, actionable error
  directing to refresh (path (b)); an **expired** session → the distinct,
  actionable error ("start a new publish" — no extension, no rebuild
  claim); a non-maintainer is rejected fail-closed.
- Unit (**consumer liveness**): a pending request past TTL transitions to
  `expired` and **its durable event surfaces** (the alerting backstop — a
  disabled/dead schedule never wedges silently); the operations note's
  schedule-enablement check is executed and recorded at landing.
- Unit (**retrieval verification**): the archive fetch **by the recorded
  source commit SHA** (provenance) is checked against the **separately
  recorded archive checksum**: the SHA-256 of the fetched bytes matches the
  recorded checksum; a **tampered or regenerated archive** (the negative
  control — a mutated copy, or bytes that differ from the pinned checksum,
  including a server-side recompression) is **rejected by the digest
  check — verification fails closed** (a re-pin requires a trusted
  operator to re-verify the source commit and record the new checksum —
  never an automatic acceptance); a fetch from a non-allowlisted source
  fails closed; the dependency-compatibility mismatch fails closed with
  cause.
- Unit (**refresh — end-to-end, path (b)**): request → scheduled consumer
  polls → claims → builds → publishes → atomic switch serves the new build
  → consumes → audit trail complete (every transition's durable event
  recorded in order).
- Unit (**failure paths — required**):
  - a **failed build** → the request is marked `failed` with cause + a
    durable failure event is recorded; a new request for the same version
    after the failure proceeds (a failed request does not block; a pending
    one does);
  - a **duplicate consume** → 409;
  - a **stale consume after lease expiry/re-claim** → 409;
  - a **pending request past TTL** → `expired` + a durable event;
  - a **forged claim/consume** (wrong binding or request ID) → 403;
  - a **recorded ref outside the protected boundary** → refused, marked
    `failed` with cause;
  - a **crashed consumer run** never marks failure — its claim lease lapses
    and the request returns to `pending`.
- Unit (**trusted-build credential split — required**): the credential-free
  build job's logs show **zero** secret availability; the publish job
  receives the artifact **by run ID via the API** and checks out no
  project source (the pinned publisher retrieval is its recorded
  exception); artifact-supplied pointers to other artifacts are rejected.
- Unit (**D2 rule 1 orthogonality**): a refresh of a **disabled** version
  re-publishes but does not auto-enable (it stays 404 until enabled).
- Unit: the ①②③ matrix and credential gates hold on every retried/refreshed
  publish (a same-source refresh is an ordinary replacement; a
  source-mismatch refresh is ③-gated).
- Unit: deduplicated-while-pending refresh requests (a second request for
  the same (project, version) while one is pending is rejected/merged per
  the recorded rule, never duplicated).
- `uv run pytest tests/unit` green; PostgreSQL CI for the state-machine
  transitions.

## Acceptance criteria

- [ ] **Retry (a) — re-drive finalize only:** a complete-staged-upload
      session with a ③-blocked finalize re-drives after the recorded
      approval; an incomplete-upload session is directed to refresh (path
      (b)); an expired session gets the distinct error; non-maintainers
      rejected fail-closed.
- [ ] **Consumer liveness:** a TTL-expired pending request's durable
      `expired` event surfaces (the schedule-disablement backstop), and
      the operator procedure (enablement check + re-arming + pending-age
      monitoring) is executed and recorded at this plan's own landing.
- [ ] **The pinned publisher retrieval verifies:** the consumer fetches the
      doc-hosting source archive **by the recorded source commit SHA via the
      repository API** (provenance — the git object identity and API
      retrieval key; the control-repo allowlist is fixed — a fetch from
      any other source fails closed); **the SHA-256 of the fetched archive
      bytes is verified against the separately recorded archive checksum
      before execution** (integrity — distinct from the commit SHA; a
      tampered, substituted, or regenerated archive is rejected by the
      digest check — negative test; changed bytes never auto-accept — a
      re-pin requires a trusted operator's re-verification); the
      dependency-compatibility check runs at start (a mismatch fails
      closed with cause); **no project source is ever checked out in the
      credential-bearing job** (the recorded retrieval is the sole
      exception).
- [ ] **Refresh (b) end-to-end:** request → poll → claim → trusted build →
      publish → atomic switch serves the new build → consume → complete
      audit trail.
- [ ] **The exact poll/claim/consume state machine holds:** pending →
      claimed(lease) → consumed | failed(cause); claim-lease expiry returns
      to pending; TTL expiry → expired; duplicate/stale consume → 409;
      forged claim/consume → 403; a crashed consumer never marks failure.
- [ ] **The trusted-build contract holds:** only recorded in-boundary refs
      are rebuilt; the build job is credential-free (zero secret
      availability in its logs); the publish job takes the artifact by run
      ID and checks out no project source (the pinned publisher
      retrieval is its recorded exception); out-of-boundary refs fail closed with
      the request marked `failed`.
- [ ] A refresh of a disabled version re-publishes but never enables.
- [ ] **Every transition emits its durable auditable event** (this plan's
      producer output; all notification assertions are
      [21](21-maintainer-failure-notifications.md)'s — this plan's
      acceptance asserts only the events).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

The TTL design-gate value (owner-approved or adjusted); the recorded
end-to-end refresh run (inside 14's proven boundary, with the exact commit);
the failure-path test output; the credential-free build job's zero-secret
log evidence; the durable-event audit samples.
