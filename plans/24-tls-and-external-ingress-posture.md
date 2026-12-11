# Plan 24 — TLS and external ingress posture

## Status

Proposed — not implemented.

**Plan type:** Engineering + Operations. **Lineage:** new plan created in the
updated-requirements replan (CORE-REL-3's TLS prerequisite and CORE-FUNC-1's
external-serving half had no plan; DESIGN.md's facts record the gap).

## Traceability

**Requirements (updated):** supports CORE-REL-3 (the TLS/ingress
prerequisite of the availability topology) and CORE-FUNC-1 (the external
serving half — TLS-terminated serving on configured domains).

**Register:** A5 (the reliability cluster), A14 (the multi-domain
boundary's TLS posture, consumed by
[30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)/[31](31-ingress-and-cdn-validation.md)
where a domain requires it). **Legacy IDs:** none (the old basis — a deleted
working-tree file, state at git `133a78f` — recorded no TLS/ingress plan;
DESIGN.md's facts are the observed evidence).

## Background & evidence

- Observed (DESIGN.md facts, `:410–413`): "single-node MicroK8s with hostpath
  storage … one API unit, no backups, no TLS, no monitoring" — the
  plain-HTTP posture is a **fact of the current deployment**, and the
  plain-HTTP state is documented as development-only.
- Observed (the charm's configuration keys, verified in
  [`charm/charmcraft.yaml`](../charm/charmcraft.yaml)): `allowed-hosts` and
  `csrf-trusted-origins` exist as charm config keys — the public-origin
  posture is configurable without new application surface.
- DESIGN.md's labeled recommendations (`:354–361`, the
  "Provider-neutral recommendations" section) are cited as **guidance
  only** — "These are recommendations, not current properties of the
  deployment" — never as claimed properties.

## Decision gates

None mandatory. **Design gate (G8, open) — the ingress mechanism for the
exercise:** e.g., the MicroK8s ingress addon with a test certificate vs. an
externally supplied test certificate — chosen and **recorded before the
exercise**; no provider capability is asserted beyond what the exercise
demonstrates.

## Goal & bounded outcome

TLS-terminated external serving on a disposable deployment: an ingress
terminates TLS in front of the API, and the charm's `allowed-hosts` and
`csrf-trusted-origins` are configured for the concrete serving origins
(both config keys **observed** in `charm/charmcraft.yaml`), with the
plain-HTTP posture documented as development-only (DESIGN.md's labeled
recommendation is the cited guidance, not a claimed property).
**This plan owns the production origin separation (adversarial review
round 3, finding 2): the control-plane host (the `/manage` admin and the
maintainer surface) is configured distinct from every served-content
host, and from every gated project's dedicated content origin (the
owner-approved dedicated-origins ruling,
[41](41-read-access-gating-login-required-projects.md)/[D7](decisions/D7-reader-identity-and-read-access-policy.md))
— concretely, a control-plane hostname routes `/manage` and the
maintainer-surface routes, and a separate docs hostname routes the
served-content catch-all. Application-side,
[03](03-project-ownership-and-maintainer-model.md)'s landed host-aware
`/manage` mounting (its recorded component, `doc_hosting/server.py`)
keeps `/manage` answering on the control-plane host only; the docs
catch-all is kept off the control-plane host by **this plan's own
ingress routing configuration** (no content routes to the control-plane
host and no control-plane routes to the content hosts — configuration,
not application code), and the routing negatives below record both
directions. Reader-session cookies are
host-only scoped to the gated project's dedicated origin.

## Scope

1. The ingress configuration for the exercise (the G8 design gate's recorded
   choice), terminating TLS in front of the API on a disposable deployment.
2. The charm's serving-origin configuration: `allowed-hosts` and
   `csrf-trusted-origins` set for the concrete origins — the control-plane
   host and the content host(s) (existing config keys; no new application
   surface).
2a. **The origin-separation configuration (this plan's landing):** the
   concrete control-plane host routing `/manage` and the maintainer
   surface; the separate docs host routing the served-content catch-all;
   cookie scopes host-only per surface (control-plane cookies never sent
   to content hosts; reader cookies host-only on each gated project's
   dedicated origin).
3. The operations note (deploy → configure → verify → recover — landing in
   the runbook location the repository's documentation set uses at
   execution) documenting the exercise and the development-only plain-HTTP
   posture.

## Non-goals

- Production certificate management or any external-infrastructure
  commitment (disposable test certificates only).
- The HA topology — [26](26-high-availability-topology.md)'s (this plan is
  its TLS prerequisite).
- Multi-domain routing for the six named domains —
  [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)/[31](31-ingress-and-cdn-validation.md)'s
  (this plan's TLS posture is referenced there where a domain requires it).
- Any application-code change of this plan's own — the config keys
  exist, the ingress is configuration, and **the host-aware mounts are
  [03](03-project-ownership-and-maintainer-model.md)'s landed component
  machinery** (03's Affected components name `doc_hosting/server.py`'s
  host-aware `/manage` mounting; a hard prerequisite): this plan
  exercises 03's landed mounts and configures the routing that fronts
  the already-host-aware application; **no unlanded behavior is
  assumed**, and this plan delivers no application code.

## Proposed approach

Deploy the disposable environment per the existing documented deployment
path ([`docs/how-to/deploy-the-poc-locally.rst`](../docs/how-to/deploy-the-poc-locally.rst));
record the G8 design-gate choice (ingress mechanism + test certificate
source); configure the ingress and the two charm config keys for the
**control-plane host and the content host(s)** (not a singular public
origin — the separated posture this plan lands); execute the verification
sequence (HTTPS fetches end-to-end,
the admin console's host/CSRF posture checks, the HTTP→HTTPS behavior
record); record teardown.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 03 — this plan's routing
  negatives test `/manage` **and [03](03-project-ownership-and-maintainer-model.md)'s
  maintainer surface** being unreachable on the docs host, and **the
  host-aware mounting they ride on is 03's landed component work**
  (03's Affected components name `doc_hosting/server.py` — the local/
  test boundary landing; 03's production deferral names this plan's
  routing exercise): this plan configures the production routing that
  fronts the already-host-aware application and asserts only what has
  landed when it lands.
- Ordering note: prerequisite 03 completes first (its maintainer surface
  and the host-aware mounts this plan's routing negatives exercise); the
  exercise runs against a disposable deployment only. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).
- Coordination (soft): [26](26-high-availability-topology.md) (its
  multi-unit topology fronts this plan's ingress posture — its hard edge is
  recorded there); [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)/[31](31-ingress-and-cdn-validation.md)
  (the multi-domain runbook references this plan's TLS posture where a
  domain requires it); [25](25-backup-and-restore.md) (the restored
  environment may adopt this plan's posture — soft note, recorded there).

## Affected components

The disposable deployment's ingress configuration (execution-time
infrastructure evidence), the charm's `allowed-hosts` and
`csrf-trusted-origins` configuration (existing keys), the operations note
(documentation at execution), no product code.

## Data model change & development-reset expectation

N/A — configuration and documentation only; the disposable deployment is
reset/torn down per the greenfield baseline.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- The fail-closed host-trust posture is current application behavior
  (existing `allowed-hosts` handling); the exercise **configures** it for a
  public origin and verifies untrusted origins are rejected — no new
  mechanism is claimed.
- The test certificate is disposable; no secret material is committed or
  recorded in evidence.
- The plain-HTTP posture is documented as development-only — the exercise
  never presents it as a supported production state.

## Rollback

Tear down the disposable deployment (manual, documented); revert the
operations note if defective. No product impact.

## Testing plan

**Ordering note:** the exercise runs against a disposable deployment at
this plan's own landing; the recorded run states the exact commit and the
G8 design-gate choice. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering contract).

- **HTTPS serving verified end-to-end:** fetched pages over TLS (a served
  documentation page; the versions API); the HTTP→HTTPS behavior is
  recorded (whatever the ingress's recorded configuration does — the
  observed behavior is the evidence, never an invented property).
- **The admin console's host/CSRF posture is verified:** the configured
  control-plane origin is accepted; an untrusted origin is rejected (the
  `csrf-trusted-origins`/`allowed-hosts` configuration doing exactly what
  the application's existing checks say).
- **The origin-separation routing negatives (this plan's own landing
  criteria — covering only the surfaces that exist at this plan's
  landing):** `/manage` and the maintainer surface are **not reachable**
  on the docs (served-content) host; served documentation is **not
  served** on the control-plane host; public projects keep their shared
  docs-host paths, unchanged. **Gated projects do not exist yet at this
  plan's landing** (their gate, dedicated origins, and reader cookies are
  [41](41-read-access-gating-login-required-projects.md)'s later
  landing — a forward pointer, never asserted here; the gated topology
  and its TLS/cookie requirements are documented provisionally in this
  plan's operations note as guidance for 41's later exercise, and
  **41 owns the full gated-origin proof on routing that has already
  landed** — no circular verification: this plan does not wait for 41).
- **The operations note is executed verbatim:** deploy → configure → verify
  → recover, with outcomes recorded at each step.
- Teardown is documented.

## Acceptance criteria

- [ ] HTTPS serving is verified end-to-end on the disposable deployment
      (fetched pages over TLS; HTTP→HTTPS behavior recorded).
- [ ] The admin console's host/CSRF posture is verified (rejects untrusted
      origins; accepts the configured control-plane origin).
- [ ] **The origin separation is proven (for the surfaces that exist at
      this plan's landing):** the control-plane host and the docs host
      are distinct; `/manage`/the maintainer surface are unreachable on
      the docs host; no documentation is served on the control-plane
      host; public projects keep their shared paths. **Gated-project
      origin and reader-cookie assertions are [41](41-read-access-gating-login-required-projects.md)'s
      own acceptance** (forward pointer — this plan's landing does not
      assume 41; its operations note documents the gated topology
      provisionally for 41's later exercise).
- [ ] The G8 design-gate choice (ingress mechanism + test certificate) is
      recorded before the exercise, and nothing about provider capability
      is asserted beyond what the exercise demonstrates.
- [ ] The operations note (deploy → configure → verify → recover) is
      executed verbatim with outcomes recorded; teardown is documented.

## Validation evidence to attach on execution

The recorded G8 design-gate choice; the executed operations note with
outcomes; the HTTPS fetch evidence and the host/CSRF verification; the
teardown record.
