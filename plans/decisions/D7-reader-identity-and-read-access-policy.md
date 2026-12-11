# D7 — Reader identity and read-access policy

## Status

PROPOSED — resolution drafted per the updated-requirements precedence.

**Revision banner (§4.3):** Revision proposed per the updated-requirements
precedence — pending owner approval. This record is **new** (created by the
updated-requirements replan); its resolution is drafted from the LT
requirements' mandatory text (M9) and the §0.3 owner ruling's boundary.
Owner ratification gates **execution** of the blocked plans (41, 42), never
their drafting or sequencing.
**Register:** A8 (the LT cluster's decision record).

## Context & evidence

The Long term requirements (verbatim, `updated-requirements.md:112–116`):

- LT-1: "A project can be configured to require users to be logged in"
- LT-1a: "The system supports limiting read access to users logged in with a
  Canonical Google account"
- LT-1b: "The system supports limiting read access to users logged in with
  an Ubuntu SSO account"
- LT-1b1: "Maintainers can configure which users have access to a read the
  versions of a project (e.g. configure a list of Ubuntu SSO accounts with
  access)"
- LT-2: "Maintainers can enable PR previews for merge requests when
  replacing RTD (note: this can go into the Sphinx Stack — but is still
  required)"

No reader authentication exists today: no plan in the old set owned the
serving path's reader identity, and
[D6](D6-project-ownership-and-contributor-identity-policy.md)(a)'s recorded
non-binding direction (an eventual external identity provider — tentative,
unselected) named neither provider the requirements name. D6's context
guardrail explicitly assumes the dashboard is not publicly accessible —
the reader-facing direction is one of the named boundaries that re-open
that guardrail (D6-as-amended names this record).

This record owns the **reader** identity policy only. The control plane's
own authentication (D6's local-account model) is untouched; the version
grammar, markers, and serving contract are
[D2](D2-versioning-schema-and-precedence.md)/[D3](D3-latest-stable-definition.md)/plan
[01](../01-serving-publication-gating-and-version-enablement.md)'s.

## Owner

Michael P (deciding owner per project convention; ratification pending)

## Options

Requirement-derived options — the requirements' own text fixes most of the
selection; what remains open is recorded as design gates in the plans:

1. **A per-project "require login" gate with dual external providers**
   (Canonical Google **and** Ubuntu SSO behind one verification mechanism)
   and maintainer-managed per-project read-access lists — the
   requirement-conforming resolution. **Chosen (drafted per M9).**
2. **A single-provider gate** (either provider alone) — **rejected:** LT-1a
   and LT-1b each name a provider as supported; dropping either contradicts
   the requirements.
3. **A global (deployment-wide) read gate rather than per-project** —
   **rejected:** LT-1 names the project as the configured unit.
4. **Deferred reader identity entirely** (D6(a)'s tentative posture) —
   **superseded by this record** for the reader-facing direction; the
   control-plane IdP direction remains tentative (D6(a)'s annotation).

## Required output

A written statement of: (a) the per-project gating setting's semantics;
(b) the supported identity providers and their verification posture; (c)
who maintains the per-project read-access lists, through which audited
surface, at which tier; (d) the fail-closed behavior for anonymous or
unauthorized readers of a gated project; (e) the PR-preview interface
boundary (what doc-hosting hosts vs. what is external to it).

## Blocks

- [41](../41-read-access-gating-login-required-projects.md) — read-access
  gating: login-required projects (implements (a)–(d)).
- [42](../42-pr-preview-publishing-and-serving.md) — PR preview publishing
  and serving (consumes (e); previews inherit 41's reader gate when it has
  landed).

## Resolution

Resolution **drafted per M9** (the LT requirements' mandatory text), pending
owner approval:

**(a) Per-project "require login" setting.** A project may be configured to
require an authenticated reader identity for **all** of its served content;
when unset (the default), the project's serving is exactly today's public
serving — byte-unchanged ([41](../41-read-access-gating-login-required-projects.md)'s
acceptance asserts both).

**Dedicated gated-content origins (owner-approved — the "Dedicated
origins (Recommended)" ruling on the escalated same-origin question):**
**each login-protected (gated) project is served from an origin that no
other project's content shares** — a dedicated gated-content origin per
gated project, with the reader's session cookie host-only scoped to that
origin and separate from the control-plane origin; the gate rejects unsafe
shared-origin configurations (a cookie `Path` or CORS policy on the shared
host is **not** an isolation boundary — RFC 6265 §8.5; CORS does not
constrain same-origin requests). **Public (non-gated) projects retain the
shared-host path layouts of CORE-FUNC-1** unchanged — an owner-approved
layout refinement recorded against CORE-FUNC-1's explicit "on specified
paths on configured domains" text (public paths unchanged; gated projects
gain a dedicated origin). The production routing/TLS/cookie posture is
owned by [24](../24-tls-and-external-ingress-posture.md) (with
[30](../30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)/[31](../31-ingress-and-cdn-validation.md));
the gate fails closed until the unique origin is proven. **Application-side
enforcement (adversarial review round 4):** the isolation is a **runtime
contract, not only ingress configuration** — each gated project records a
**dedicated-origin binding with a verification state**; the serving path
performs an **authoritative request-Host check** (canonicalized
scheme/host/port with a proxy allowlist — never a blind
`X-Forwarded-Host` read) and serves a gated project's content,
versions-API entries, PDFs, metadata, and redirects **only** on its bound
origin, rejecting every other host fail-closed (per D7(d)) whatever the
ingress does; an **unset or unverified binding refuses to serve** (and
denies the origin); the
binding is **unique across all projects** (no other gated project, no
public project, no control-plane or preview host) and **re-verified at
path-move/layout-change switches**. **Host→project exclusivity (the
reverse binding direction — adversarial review round 5, finding 1):** a
gated project's bound dedicated origin serves **only** that project —
any request on it resolving to another project (public, gated, or
preview), to a general `Redirect` row outside the project, or to the
versions API for another root is **refused fail-closed by the
application before path-match/redirect-resolution and
metadata-discovery**, whatever the ingress routes to the app — the
ruling's "an origin **no other project's content shares**" is enforced
in both directions by the application, never by the unique origin
alone. **The binding-verification permission is deployment staff only**
(proposed security policy, consistent with the domain-tier posture —
no CI, no maintainer self-verification; the recorded verification is a
trusted deployment-staff proof, audited). **No risk
acceptance is recorded** (none required — the isolation is implemented).

**(b) Providers.** **Canonical Google accounts AND Ubuntu SSO accounts**,
both supported, **behind one external-identity verification mechanism**
(the representation is [41](../41-read-access-gating-login-required-projects.md)'s
**design gate, verified at execution** — no provider capability is asserted
beyond what that exercise demonstrates; neither provider is privileged
above the other).

**(c) Read-access lists.** **Per-project read-access lists maintained by
maintainers of the project (+ staff per the standing tier)** — audited,
[07](../07-operation-authorization-enforcement.md)'s operation-table tier;
a listed reader may read the project's gated versions, a non-listed
authenticated reader may not.

**(d) Anonymous access fails closed.** An unauthenticated reader of a gated
project is **rejected** — the exact form (redirect-to-login vs. 403/404)
is **this record's own ruling, recorded at amendment time**; until the
owner records it, [41](../41-read-access-gating-login-required-projects.md)'s
tests assert the rejection against whichever form the ratified record
names (the rejection itself is mandatory in every reading — only its form
is the ruling). Identity-resolution errors fail closed in every case.

**(e) LT-2 interface (recorded).** doc-hosting **hosts PR previews** per
[42](../42-pr-preview-publishing-and-serving.md)'s secure acceptance
contract (the pinned build→publish handoff and the serving-side preview
class); the **stack-side build-workflow generalization is external** — a
commitment to the Sphinx Stack recorded here as the requirement's own note
("this can go into the Sphinx Stack — but is still required"), never a
dependency of plan 42's landing (the trusted job consumes any built
artifact through the same handoff).

**Boundary notes (recorded):** the D6 context guardrail is **re-opened by
this direction** — [41](../41-read-access-gating-login-required-projects.md)'s
landing records the guardrail re-check as a companion amendment note
(D6-as-amended names this record as one of the boundaries). Reader
authorization **composes with, never replaces**, publication gating
(plan [01](../01-serving-publication-gating-and-version-enablement.md)'s
membership gate stays the serving state in every case).

### Followups

- Owner ratification of this record (the §4.3 banner) gates execution of
  plans 41/42 — never their drafting or sequencing.
- The (d) rejection-form ruling is recorded at the record's amendment time;
  the fail-closed rejection itself is fixed by (d).
- Deferred to the plans: the verification mechanism's representation
  ([41](../41-read-access-gating-login-required-projects.md)'s design gate);
  the preview fork policy (gate G7,
  [42](../42-pr-preview-publishing-and-serving.md)).
