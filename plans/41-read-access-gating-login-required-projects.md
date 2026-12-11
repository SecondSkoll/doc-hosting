# Plan 41 — Read-access gating: login-required projects

## Status

Proposed — not implemented. Aligned with
[D7](decisions/D7-reader-identity-and-read-access-policy.md) (proposed per
the updated-requirements precedence — revision pending owner approval; a
new decision record created in the updated-requirements replan).

**Plan type:** Engineering (Long term). **Lineage:** new plan created in
the updated-requirements replan (LT-1/1a/1b/1b1 and LT-2's identity
cluster had no plan; D6(a)'s tentative IdP direction is superseded where
D7 rules reader identity).

## Traceability

**Requirements (updated):** LT-1, LT-1a, LT-1b, LT-1b1; refines
CORE-FUNC-1 for the gated class (the owner-approved dedicated-origins
layout ruling: public shared paths unchanged; each gated project on a
dedicated origin).

**Register:** A8 (the LT cluster's decision half). **Legacy IDs:** none
(the old basis — a deleted working-tree file, state at git `133a78f` —
had no read-gating plan; D6(a)'s tentative direction was the only related
text).

## Background & evidence

- LT-1/1a/1b/1b1 (verbatim, `updated-requirements.md:112–115`): "A project
  can be configured to require users to be logged in … limiting read access
  to users logged in with a Canonical Google account … an Ubuntu SSO
  account … Maintainers can configure which users have access to read the
  versions of a project (e.g. configure a list of Ubuntu SSO accounts with
  access)."
- No reader authentication exists today; no current plan owned the serving
  path's reader identity. D6(a)'s recorded non-binding direction (an
  eventual external identity provider, tentative/unselected) is annotated
  superseded-where-D7-rules; the control-plane IdP direction remains
  tentative.
- D6's context guardrail assumes the dashboard is not publicly accessible —
  **the D6 guardrail re-check is a required companion amendment of this
  plan's landing** (public read-gating changes the internal-deployment
  assumption; D6-as-amended names this plan as one of the boundaries that
  re-open the guardrail).

## Decision gates

[D7](decisions/D7-reader-identity-and-read-access-policy.md) — proposed per
the updated-requirements precedence (revision pending owner approval). Its
resolution drafts: (a) a per-project "require login" setting; (b) providers
= **Canonical Google accounts AND Ubuntu SSO**, both behind one
external-identity verification mechanism; (c) per-project read-access lists
maintained by maintainers; (d) anonymous access to a gated project fails
closed; (e) LT-2's interface recorded. **Design gate (this plan's own, G8-class,
open): the representation of the external-identity verification mechanism —
verified at execution; no provider capability is asserted beyond what the
exercise demonstrates.** This plan consumes D7's draft resolution and
re-decides nothing; the record's own rulings (e.g. D7(d)'s
redirect-to-login vs. 403/404 choice, recorded at the record's amendment
time) bind this plan's tests.

## Goal & bounded outcome

A per-project "require login" setting; when set, serving for that project
requires an authenticated reader identity per D7 — **Canonical Google
accounts AND Ubuntu SSO**, both behind one external-identity verification
mechanism (representation is this plan's design gate, verified at
execution — no provider capability asserted beyond what the exercise
demonstrates) — with maintainer-managed per-project read-access lists
(audited, [07](07-operation-authorization-enforcement.md)'s tier);
unauthenticated or unauthorized readers fail closed (D7(d)'s recorded
behavior as ruled). Anonymous serving of non-gated projects is
byte-unchanged.

## Scope

1. **The external-identity verification mechanism + reader-session handling
   at the serving path:** the recorded representation (design gate) of the
   one verification mechanism fronting both providers; reader sessions at
   the serving path for gated projects.
2. **The gate setting + read-access-list storage and CRUD:** the per-project
   "require login" setting and the per-project read-access lists
   (maintainer-managed, audited, [07](07-operation-authorization-enforcement.md)'s
   tier — maintainers of the project + staff, M8).
3. **Composition with [01](01-serving-publication-gating-and-version-enablement.md)'s
   membership gate:** reader authorization **composes with, never replaces,
   publication gating** (a gated project's reader must satisfy both: the
   version's publication must be enabled and a member of the session's
   identity, and the reader must be authenticated and listed).
4. **The D6 guardrail re-check recorded** (public read-gating changes the
   internal-deployment assumption — recorded as this plan's companion
   amendment note, cross-referenced from D6-as-amended).

5. **Gate-surface completeness and cache safety (adversarial finding 10):**
   the gate covers **every read surface of a gated project** — HTML pages,
   **PDF objects**, and the **versions-API entries for a gated project**
   (the public unauthenticated
   [`/api/v1/versions`](../doc_hosting/server.py) — a gated project's
   version list, labels, and commit hashes must not leak to anonymous
   readers; the API responses for gated projects are rejected per D7(d)'s
   recorded form for anonymous identities, and listed readers receive
   only their projects' data); and gated responses carry
   **`Cache-Control: private` (no-store) and `Vary`** on the reader
   credential so no shared cache/CDN
   ([31](31-ingress-and-cdn-validation.md)'s exercise) can serve a gated
   page to an anonymous reader; and **reader-credential project
   authorization isolation (owner-approved design — the "Dedicated
   origins" ruling; adversarial review round 3, finding 1): each
   login-protected (gated) project is served from an origin that no
   other project's content shares** — a dedicated gated-content origin
   for the project, with the reader's session cookie **host-only scoped
   to that origin and separate from the control-plane origin** (never a
   cookie `Path` on a shared host and never a CORS policy as the
   isolation: on a shared host those are **not** a browser security
   boundary — RFC 6265 §8.5; CORS does not constrain same-origin
   requests). Public (non-gated) projects retain the shared-host path
   layouts of CORE-FUNC-1 unchanged (the owner-approved layout
   refinement). **Fail closed until proven:** the gate refuses to serve
   a gated project until its routing, TLS, and unique-origin
   configuration are verified
   ([24](24-tls-and-external-ingress-posture.md)'s and
   [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)/[31](31-ingress-and-cdn-validation.md)'s
   landing criteria prove the origin separation — hard dependencies).
   No risk acceptance is recorded. **Application-side enforcement (the
   gate itself, not the ingress — adversarial review round 4, finding
   1):** the data model gains a per-project **dedicated-origin binding**
   (the gated project's bound content host) with a recorded
   **verification state**; the serving path performs an authoritative
   **request-Host check** — a gated project's content, versions-API
   entries, PDF objects, metadata, and redirects are served **only** when
   the request arrives on the project's bound dedicated origin
   (canonicalized: scheme, host, and port per the recorded canonical-origin
   URL rules — never a blind `X-Forwarded-Host` read; the proxy/trust
   boundary is the G8-class design gate, with a **proxy allowlist** so
   forwarded headers are honored only from trusted proxies); any request
   on any other host — a shared docs host, the control-plane host, a
   preview host, or any extra hostname routed to the app — is
   **rejected fail-closed** per D7(d), whatever the ingress does. The
   gate **refuses to serve while the binding is unset or unverified**.
   **Uniqueness constraint (enforced at binding):** a bound origin is
   unique across ALL projects — no other gated project, no public
   project, and no control-plane or preview host may share it (rejected
   at binding time). **Path moves and layout changes
   ([30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)'s
   machinery) carry the binding and re-verify uniqueness at their
   switch** (a move that would collide or orphan a gated binding fails
   closed).
6. **Host→project exclusivity (the reverse binding direction — adversarial
   review round 5, finding 1; the ruling's own "an origin **no other
   project's content shares**" made enforceable):** a gated project's
   bound dedicated origin serves **only** that project — both directions
   of the binding are enforced, not the project→Host side alone. On a
   gated project's bound origin, any request that resolves to **any
   other project's content** — a public project (e.g. `c-origin/<A-root>/…`),
   another gated project, or a preview — **to a general `Redirect` row
   outside the gated project, or to the versions API for any other
   root, is refused fail-closed by the application (D7(d))**, whatever
   the ingress routes to the app: **the Host→project exclusivity check
   runs before the path-match/redirect-resolution and metadata-discovery
   steps** (no path-based project match, redirect resolution, or
   versions/metadata discovery occurs on a gated origin for a foreign
   root first). **Unique origin alone is not the isolation** — the
   application-side check enforces it. **The same direct-to-app,
   ingress-bypassed negatives apply** (the negative fixture:
   `c-origin/<A-root>/evil.html` — public project A's content on
   project C's bound origin — is refused).

## Non-goals

- Changing the control plane's own authentication (D6's local-account model
  stands; D7 governs **reader** identity only).
- PR previews' gating behavior — [42](42-pr-preview-publishing-and-serving.md)
  (previews inherit this plan's reader gate when it has landed — recorded
  there).
- Any anonymous-access change for non-gated projects (byte-unchanged is an
  acceptance).

## Proposed approach

Record the design-gate representation choice before implementation; add the
gate setting and read-access-list storage with audited maintainer CRUD
(both tier-enforced inside their service functions); wire the serving path
so a gated project's requests resolve the reader session through the
external-identity verification mechanism and check the access list before
[01](01-serving-publication-gating-and-version-enablement.md)'s membership
gate (composed, never bypassed); fail closed on every unresolvable
identity-resolution error. Record the D6 guardrail re-check as the landing's
companion note.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** 07, 24, 30, 31, D7 — the tier
  table the gate/list mutations join; the reader-identity policy; and
  the origin-separation owners (24's TLS/routing posture, 30's
  multi-domain runbook, 31's executed routing validation) — the gate
  fails closed until the dedicated gated-content origin's routing/TLS
  are proven (all are earlier-numbered; no forward edge).
- Ordering note: prerequisites 07/D7 complete first; the LT sequence lands
  last and never weakens [01](01-serving-publication-gating-and-version-enablement.md)–[08](08-minimal-publish-credential-cutover.md)'s
  guarantees (the pre-landing posture is today's public serving — the gate
  defaults fail-closed to absent). No coupled-landing mechanism of any kind
  exists (the [README](README.md) ordering contract).
- Coordination (soft): [42](42-pr-preview-publishing-and-serving.md)
  (gated previews interplay — recorded either way).

## Affected components

`doc_hosting/server.py` (the serving path's reader-session resolution,
the **authoritative request-Host check against the bound dedicated
origin**, and the gate check for gated projects), `doc_hosting/registry/models.py`
(the gate setting + read-access lists + **the dedicated-origin binding
with its verification state and the cross-project uniqueness
constraint**), `doc_hosting/registry/services.py` (the gate/list CRUD +
tier checks; the composed reader-authorization helper; **the binding
CRUD with the uniqueness rejection and the verification-state
transitions; the Host→project exclusivity check ahead of
path-match/redirect-resolution and metadata/versions discovery**), the
login surface (option-dependent rendering),
`tests/unit/`.

## Data model change & development-reset expectation

Schema change: the per-project "require login" setting, the read-access
lists, **and the dedicated-origin binding (the gated project's bound
content host) with its recorded verification state, the cross-project
uniqueness constraint, and the bidirectional binding registry — the
reverse index of bound origins → their owning gated project — that the
serving path's Host→project exclusivity check reads (a bound origin's
serving resolves to exactly its owning project; an unset or unverified
binding denies the origin too, fail-closed)**. Additive on fresh state;
no backfill proposed or permitted.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- **Fail closed everywhere:** an unauthenticated reader of a gated project
  is rejected per D7(d)'s recorded behavior; a **non-listed** authenticated
  reader is denied; **identity-resolution errors fail closed** (never a
  silent allow); the verification mechanism's failure states reject.
- **Cross-project credential isolation (the dedicated-origins ruling):**
  reader credentials authorize only the listed projects' content, and a
  gated project's content is served from a dedicated origin that no
  other project's content shares — so script served from another
  project's pages cannot use a reader's session against a gated project
  (different origin: the browser's same-origin policy applies, and the
  reader's cookie is host-only scoped to the gated project's origin).
  **A cookie `Path` and a CORS policy are explicitly rejected as
  isolation mechanisms** — on the shared host of the required layout
  they do not stop the attack; only a separate origin does.
- **The gate composes with 01's membership gate** — it never replaces
  publication gating (a listed reader of a disabled version still 404s).
- **The D6 guardrail re-check is recorded** (public read-gating changes the
  internal-deployment assumption — the companion amendment note).
- Injection/XSS conventions of [11](11-reader-version-switcher.md)/[12](12-non-default-version-banner.md)
  apply to any login surface (every dynamic value escaped; no reflection of
  request input).
- Gate/list mutations are audited with actor attribution; no secrets in
  payloads.

## Rollback

Per standing rule 1 (fail-closed rollback — see [README](README.md)): this
plan installs a **reader-authorization gate**, so a bare revert is
prohibited once landed — reverting would open gated projects to anonymous
readers while the serving routes remain available. The rollback is exactly
one of: **(a) retain the guards** — revert only non-guard commits, keeping
the gate, its negative tests, and the read-access lists in place; or
**(b) stop gated serving first** (an explicit operator action: disable the
gated projects' serving or stop the service), revert, and **prove** with
this plan's negative tests that an anonymous reader is still rejected
before re-enabling.

## Testing plan

**Ordering note:** the LT sequence lands last; its fixtures are published,
enabled versions behind the gate, exercised against a disposable
deployment; the recorded run states the exact commit. No coupled-landing
mechanism of any kind exists (the [README](README.md) ordering contract).

- Unit: a **gated** project rejects an **anonymous** reader per D7(d)'s
  recorded behavior (the exact rejection form asserted as ruled at the
  record's amendment time).
- Unit: a listed Ubuntu SSO account reads; a **non-listed authenticated**
  account is denied; a Canonical Google login reads per configuration.
- Unit: **identity-resolution errors fail closed** (a forced
  verification-mechanism failure rejects, never allows).
- Unit: **composition with 01's gate:** a listed reader of a **disabled**
  version still 404s (the reader gate never replaces publication gating).
- Unit: **non-gated serving is byte-unchanged** (fetched-byte comparison
  before/after this plan's landing for a non-gated project's pages).
- Unit (**gate-surface negatives**): an anonymous request for a gated
  project's **versions-API entry** is rejected (no version-list/commit-hash
  leak); an anonymous request for a gated project's **PDF object** is
  rejected; a listed reader's API response contains only their projects'
  data.
- Unit (**cache safety**): gated responses carry `Cache-Control:
  private`/no-store and `Vary` on the reader credential; a
  cache-behavior negative (a probe asserting an anonymous follow-up
  request cannot be served a cached gated page).
- Unit (**wrong hosted domain**): a Google account **outside Canonical's
  hosted domain** (a non-Canonical Google account) is **denied** — the
  verification mechanism checks the hosted domain, not merely "a Google
  account"; the denial is the recorded D7(d) form.
- Unit (**cross-project reader-credential isolation, co-hosted as in
  production**): projects A (public) and C (gated) are **co-hosted on the
  shared host exactly as the production path layout co-hosts public
  projects**, while C's gated content is served from its dedicated
  origin: script served from A's pages **cannot fetch C's gated content
  with a listed reader's credentials** (the reader's cookie is host-only
  scoped to C's dedicated origin — never sent on the shared host — so
  the fetch is unauthenticated and rejected per D7(d)); **the unsafe
  configuration is rejected by its own fixture:** a same-host A+C
  configuration — gated content on the shared host with only a cookie
  `Path` or a CORS policy — is **rejected by the gate fail-closed**
  (serving C that way is refused, never tested as a working isolation);
  **an authorized direct fetch by a listed reader of C, from C's own
  dedicated origin, still succeeds**; and **external navigation** (a
  browser following a link from A's pages to C's dedicated origin)
  **works for the authorized reader** — the isolation blocks the
  credentialed cross-origin script path, never legitimate navigation;
  gated content is never served on the control-plane origin.
- Unit (**the dedicated-origin binding enforcement**): a gated
  project's content, versions-API entries, PDF objects, metadata, and
  redirects requested on the **shared docs host** are **refused
  fail-closed** per D7(d); the same request on **any extra hostname**
  routed to the app is refused; the same request on the **bound dedicated
  origin** serves for an authorized reader — the ingress is bypassed in
  these negatives (a direct request to the app proves the application
  refuses, never only the routing).
- Unit (**binding uniqueness negatives**): two gated projects binding
  the same origin are **rejected at binding time**; a gated project
  binding a host equal to a public project's docs host, the
  control-plane host, or a preview host is **rejected**; the binding's
  uniqueness is **re-verified at a path-move/layout-change switch**
  ([30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)'s
  machinery — a colliding or orphaning move fails closed).
- Unit (**verification state**): an **unset or unverified** binding
  means the gate **refuses to serve** the gated project at all (fail
  closed); the verification transition is audited. **The
  binding-verification permission (proposed security policy,
  consistent with [07](07-operation-authorization-enforcement.md)'s
  domain-tier posture): deployment staff only** — no CI and no
  maintainer self-verification (a maintainer cannot verify their own
  project's binding; the recorded verification is a trusted
  deployment-staff proof, audited).
- Unit (**Host→project exclusivity — the reverse direction**): on
  gated project C's bound dedicated origin, a request for **public
  project A's root** (`c-origin/<A-root>/evil.html` — the ingress-bypassed
  direct-to-app negative) is **refused fail-closed**; so is any request
  resolving to another gated project, to a preview, to a general
  `Redirect` row outside C, or to the versions API for any other root —
  **each refused before path-match/redirect-resolution and
  metadata-discovery**. The existing direction's negatives stand: C's
  content is refused on every other host, and the legitimate reader's
  direct fetch on C's origin succeeds.
- Unit (**trust/proxy handling**): forwarded Host headers are honored
  **only from the allowlisted proxies** (a direct spoofed
  `X-Forwarded-Host` from a non-allowlisted source is ignored — the
  authoritative Host is used and the request is refused off-origin);
  the canonical-origin normalization (scheme/host/port) is applied
  before comparison.
- Unit: gate/list mutations are **audited and tier-enforced**
  (maintainers of the project + staff; other identities rejected
  fail-closed).
- Unit: any login surface's rendered values escape dynamic content (the
  11/12 injection/XSS conventions asserted).
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] A gated project rejects an anonymous reader per D7(d) (recorded).
- [ ] A listed Ubuntu SSO account reads; a non-listed authenticated account
      is denied; a Canonical Google login reads per configuration.
- [ ] Identity-resolution errors fail closed.
- [ ] The reader gate composes with — never replaces —
      [01](01-serving-publication-gating-and-version-enablement.md)'s
      membership gate (a listed reader of a disabled version still 404s).
- [ ] Non-gated serving is byte-unchanged.
- [ ] **Gate-surface completeness:** HTML, PDFs, and the versions-API
      entries of a gated project all reject anonymous readers (no
      version-list/commit-hash leak); a listed reader's API access is
      scoped to their projects.
- [ ] **Cache safety:** gated responses carry `Cache-Control: private`
      and `Vary`; the cache negative proves an anonymous reader cannot be
      served a cached gated page.
- [ ] **Wrong hosted domain:** a non-Canonical Google account is denied
      (hosted-domain verification — a negative test, not only the
      positive).
- [ ] **Dedicated gated-content origin (the owner-approved ruling):**
      each gated project's content is served from an origin no other
      project's content shares, its reader cookies host-only scoped to
      that origin and separate from the control-plane origin; **the
      shared host is not accepted as a gated-content origin** (a
      same-host configuration with only a cookie `Path` or CORS policy
      is rejected fail-closed — never a working isolation); public
      projects' shared paths are unchanged; the gate fails closed until
      the dedicated origin's routing/TLS are proven.
- [ ] **The dedicated-origin binding is enforced in the application:**
      a gated project's content, versions-API entries, PDFs, metadata,
      and redirects are served **only** on its bound dedicated origin
      (authoritative request-Host check — canonicalized scheme/host/port
      with the proxy allowlist); requests on the shared docs host, the
      control-plane host, a preview host, or any extra hostname are
      refused fail-closed **even with ingress routing them to the app**
      (negative tests); an unset or unverified binding means the gate
      refuses to serve; the binding is **unique across all projects**
      (uniqueness rejected at binding time and re-verified at
      path-move/layout-change switches).
- [ ] **Host→project exclusivity (the reverse binding direction):** a
      gated project's bound dedicated origin serves **only** that
      project — a request on it resolving to another (public or gated)
      project, a preview, a `Redirect` row outside the project, or the
      versions API for another root is **refused fail-closed by the
      application before path-match/redirect-resolution and
      metadata-discovery** (negative tests: `c-origin/<A-root>/…` and
      the other-host/refusal classes above), whatever the ingress does;
      **an unset or unverified binding denies the origin as well, fail
      closed**.
- [ ] **Cross-project reader-credential isolation:** script served from
      another project's pages cannot use a listed reader's credentials to
      fetch a gated project's content (the co-hosted fixture above — the
      credentialed cross-origin fetch is blocked; **gated content is
      never served on the control-plane origin**); a listed reader's own
      access from their gated project's dedicated origin works unchanged,
      and external navigation from public projects works.
- [ ] Gate/list mutations are audited and tier-enforced (maintainers +
      staff; fail-closed otherwise).
- [ ] The D6 guardrail re-check is recorded as the landing's companion
      note.
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

D7's resolution (linked — including D7(d)'s recorded rejection form); the
design-gate representation record; the executed both-provider verification
evidence; the fail-closed and composition test output; the guardrail
re-check note; CI run link.
