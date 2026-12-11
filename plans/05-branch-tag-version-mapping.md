# Plan 05 — Branch/tag to version mapping (binding and credential store)

## Status

Proposed — not implemented. Aligned with
[D2](decisions/D2-versioning-schema-and-precedence.md) (DECIDED — not
implemented, amended per the updated-requirements precedence — revision
pending owner approval) and consuming
[D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)
(DECIDED — not implemented, amended per the updated-requirements precedence).

**Plan type:** Engineering. **Lineage:** formerly plan 12 (renumbered and
amended in the updated-requirements replan; the mapping scope is unchanged
in kind).

## Traceability

**Requirements (updated):** CORE-CONF-3/4/6/8/10, CORE-SEC-1, HV-CONF-3;
supports CORE-FUNC-4 (the ref→label resolution inside the update flow),
CORE-PERF-3 (the timed mapping step), HV-FUNC-1 (label resolution for
automation-selected refs).

**Legacy IDs:** SC-3, RC-5 (part) — historical cross-reference only (the
old assessment basis is a deleted working-tree file; state at git
`133a78f`); the D6 authorised-repository binding + CI-credential **data
model** (enforcement is [07](07-operation-authorization-enforcement.md)'s,
endpoint integration is [08](08-minimal-publish-credential-cutover.md)'s).

## Background & evidence

- SC-3 (Partial): "The publisher defaults to a tag name on tag pushes, or
  `latest` otherwise, and accepts `--version`; no configurable branch/tag
  mapping is stored or applied" — verified: `default_version()`
  ([`scripts/publish.py:64–70`](../scripts/publish.py)) reads
  `GITHUB_REF_TYPE`/`GITHUB_REF_NAME`; the CLI accepts `--version`
  (`main`, `:199+`, arg at `:213–217`); nothing stores a mapping —
  version choice is per-invocation, never configured.
- No publication carries source-ref identity or provenance
  ([`models.py:75–98`](../doc_hosting/registry/models.py) — verified: the
  assessment's "no … branch/tag identity" gap).

## Decision gates

[D2](decisions/D2-versioning-schema-and-precedence.md) — DECIDED — not
implemented (amended per the updated-requirements precedence). Mapped labels
follow D2's decided rules: the default version name is the **source
constant** (the branch or tag name stored **verbatim** at first publish);
acceptance is constrained only by the project's optional source-ref
allow-rule (below) — label constraints bind at **enablement**, not
acceptance ([04](04-versioning-schema-and-ordering.md) homes them). D2 names
the allow-rule's design "a plan 05 detail"; this plan owns it. D6
(DECIDED, amended) adds the authorised-repository binding, the repo-scoped
CI credential, and the recorded-as-claims attestation this plan stores; its
amended clause (c) fixes the binding/credential tier (maintainers and
staff), recorded in [07](07-operation-authorization-enforcement.md)'s
operation table.

## Goal & bounded outcome

A configurable mapping from a repository's branch/tag names to served version
labels, stored in the control plane and applied at publish time, replacing the
hard-coded tag-or-`latest` default; **plus** the control-plane stores D6's
automation model needs: the authorised-repository binding with its
repo-scoped CI credential, the optional source-ref allow-rule, and the
recorded attestation claims. Bounded: one mapping mechanism with an audited
admin surface and a defined fallback for unmapped refs, and the binding/
credential/claims data model whose *enforcement* lives in
[07](07-operation-authorization-enforcement.md) and whose *endpoint
integration* is [08](08-minimal-publish-credential-cutover.md)'s landing
matrix. **This plan's own landing covers the validate helpers, the stores,
and the recording — service/unit level; the endpoint/route integration of
those checks is 08's landing matrix, never this plan's.** **Field ownership
(shared contract, cycle-free):** [04](04-versioning-schema-and-ordering.md)
owns the **raw source field** (the verbatim source ref — a hard dependency:
this plan's enable-boundary assertions consume 04's admission/alias/
enablement machinery); this plan **adds** the attestation/binding envelope
to the same record and never re-records the raw field.

## Scope

1. Mapping storage: project-scoped rules (branch/tag pattern → version label)
   with service functions + thin admin adapter; every rule mutation audited.
   Exact rule shape (exact names vs. small pattern classes) is an engineering
   option settled at review — full regex discovery is explicitly
   [15](15-regex-branch-tag-discovery.md)'s, not this plan's. **Mapping-rule
   and allow-rule CRUD tier: maintainers of the project + staff per D6(c)
   as amended, via [07](07-operation-authorization-enforcement.md)'s operation
   table (M8; the mutations join the table at their own landing, fail-closed
   when identity cannot be resolved).**
2. **Source-ref allow-rule (D2(a)/D6(b)② — this plan's design detail):** an
   optional per-project rule over source refs (regex grammar deliberately
   unspecified here — distinct from
   [15](15-regex-branch-tag-discovery.md)'s discovery patterns) applied at
   **acceptance only**, independent of visibility/enablement; **unset =
   nothing is blocked at acceptance**; a ref failing the rule is a **hard
   reject** (D6 ② — never approval-overridable). This plan owns the rule's
   **evaluation helper**; its endpoint enforcement is
   [08](08-minimal-publish-credential-cutover.md)'s landing matrix.
3. Application: the publish path resolves the triggering ref's version label
   from the mapping before `begin_upload`; **unmapped refs publish under the
   verbatim source constant** (D2's default). The fallback is a
   **label-selection layer, never an authorization layer**: rejecting an
   unmapped ref would contradict D2(a) (refs are accepted subject *only* to
   the optional allow-rule). Ref-level rejection is owned exclusively by
   [14](14-publish-triggers-on-merge-and-tag.md)'s protected-ref boundary
   (GitHub-side; no secrets exposed) and the optional source-ref allow-rule
   (acceptance-side; D6 ② hard reject — enforced at the endpoint by
   [08](08-minimal-publish-credential-cutover.md)). Mapped labels
   that are unsafe (e.g. containing `/`) or exactly `default`/`stable`/
   `latest` follow D2: the version is stored but **cannot be enabled until
   given a safe custom alias** ([04](04-versioning-schema-and-ordering.md)
   homes the alias lifecycle, including the numeric-alias-on-public
   confirmation flow).
4. **Source-ref identity + authorised-repository binding + attestation
   recording (this plan's schema items):** when a publish resolves a version
   from a triggering ref, the publication (or its upload session) records:
   (a) the **current source-ref identity** — ref type (branch or tag) and
   ref name — the identity [16](16-superseded-version-auto-disable.md)
   consumes, recorded once here instead of being re-derived downstream;
   (b) the **authorised-repository binding** the publish authenticates
   against — this plan homes the binding store (per D6(b)① — mechanism
   proposal, settled at review) **including the binding's repo-scoped CI
   credential, stored hashed** (never plaintext, never logged; bindings and
   their credentials including rotation are managed by maintainers and
   staff per D6(c) as amended, and the mutations join
   [07](07-operation-authorization-enforcement.md)'s operation table); and
   (c) the **self-reported attestation fields** (repository, branch-or-tag,
   commit hash) recorded verbatim as **claims, not cryptographic proof**
   (D6(b)). This closes the gap the assessment names ("no … branch/tag
   identity", [`models.py:75–98`](../doc_hosting/registry/models.py)).
   **One authoritative source record:** the version's provenance is exactly
   this recorded attested binding + ref claims — there are **no dual
   authoritative refs**; a mapping-resolved or overridden **label is never
   provenance**. A replacement whose recorded source mismatches requires
   maintainer/staff approval (D6 ③ — enforced at the endpoint by
   [08](08-minimal-publish-credential-cutover.md)); on approval the
   **approved publishing provenance is updated while the version keeps its
   identity and URL**; a new commit from the *same* source is an ordinary
   replacement, never a conflict.
5. Where the resolution runs (publisher script vs. workflow vs. API) is an
   engineering option; the mapping's authoritative copy lives in the control
   plane either way.

**`--version` label selection (bounded):** the explicit `--version` override
wins over the mapping's **label selection only**. It **never invents source
provenance** — it sets no branch/tag/repository claim: the recorded
provenance for an override publish is the publish's own attested binding +
ref claims (Scope item 4), exactly as for any publish — and it **never
bypasses the binding or allow-rule checks** ([08](08-minimal-publish-credential-cutover.md)
enforces them on every publish at the endpoints) or D2's enablement/
collision rules (an unsafe or reserved override label stores but cannot
enable without a safe alias). The override maps to the **servable-label**
input only — **never to the source-ref field** ([04](04-versioning-schema-and-ordering.md)'s
two-field separation consumes the attested ref as the source; the override
chooses the *label*); the exact mapping from CLI flag to request field is an
engineering detail deferred to review; the *separation* (label selection vs.
provenance) is policy.

## Non-goals

- Regex-based discovery of *new* branches/tags — [15](15-regex-branch-tag-discovery.md).
- Automatic publish *triggers* — [14](14-publish-triggers-on-merge-and-tag.md).
- Superseded-version auto-disable — [16](16-superseded-version-auto-disable.md).
- **Endpoint enforcement** of the binding/allow-rule/credential checks —
  [08](08-minimal-publish-credential-cutover.md) (this plan stores the data
  and owns the validate helpers; 08 integrates them at the routes; the
  legacy-secret removal is also 08's cutover). This plan's landing includes
  **no end-to-end enforcement claims**: those checks are 08's landing
  matrix.
- The opaque internal upload namespace for unsafe sources —
  [04](04-versioning-schema-and-ordering.md)'s.

## Proposed approach

Store mapping rules on the project; resolve label at publish; enforce D2's
acceptance on every mapped label exactly as `begin_upload` enforces it on
manual labels (single rule location). The binding + credential store and the
claims recording ride the same control-plane conventions (service functions
+ thin dashboard adapter, audited mutations, hashed secret storage per
existing `secret_hash` hygiene conventions — the *legacy* field's removal is
08's cutover, not this plan's). The trigger/push flow this feeds is 14's;
the two reviews should align on where resolution runs.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** D2, 04, 03 — the mapping policy; the admission/alias/enablement machinery and raw source field its envelope joins; and 03's membership model, which the rule/mapping/allow-rule CRUD tiers' maintainers-of-the-project check enforces against.
- Ordering note: prerequisite 04 (and its chain 01/02) completes first; its
  publish/recording landing tests are **state-aware
  pre/post-[08](08-minimal-publish-credential-cutover.md)** (before plan 08
  the legacy pair, after it the cutover pair), and the recorded run states
  which applied. No coupled-landing mechanism of any kind exists
  (the [README](README.md) ordering contract).
- Coordination (soft): [14](14-publish-triggers-on-merge-and-tag.md) (its
  protected-ref gate consumes the mapping's fallback; D6's CI-secret
  credential model is wired there after
  [08](08-minimal-publish-credential-cutover.md)'s cutover),
  [15](15-regex-branch-tag-discovery.md)
  (extends the rule shape and **hard-depends on this plan** — the edge is
  recorded there; its discovery filter is distinct from this plan's
  acceptance-time allow-rule), [16](16-superseded-version-auto-disable.md)
  (consumes the source-ref identity recorded by this plan's scope item 4 —
  hard edge on this plan recorded there),
  [07](07-operation-authorization-enforcement.md) (binding/credential/approval
  mutations join its table),
  [08](08-minimal-publish-credential-cutover.md) (its cutover rejects the
  legacy secret this plan's credential store replaces; **endpoint
  enforcement of this plan's helpers is 08's landing matrix**).

## Affected components

`doc_hosting/registry/models.py` (mapping storage + source-ref identity,
authorised-repository binding + hashed CI credential, and attestation-claims
fields on `Publication`/`UploadSession`), `doc_hosting/registry/services.py`
(rule CRUD + resolution + identity/binding/claims recording + the allow-rule
evaluation helper), `doc_hosting/registry/admin.py` (adapter), possibly
`scripts/publish.py`/`.github/workflows/publish-docs.yaml` (where resolution
runs, option-dependent; the `--version`-to-servable-label input mapping is
engineering-settled), `tests/unit/`.

## Data model change & development-reset expectation

Schema change: mapping rules, the recorded source-ref identity (ref type,
ref name), the **authorised-repository binding + hashed repo-scoped CI
credential**, and the **attestation-claims fields** — on fresh state; no
backfill proposed or permitted (nothing to convert — no mappings, bindings,
or provenance exist today).

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- Fail closed: an unmapped (or ambiguously mapped) ref never silently maps to
  a guess; the chosen fallback is explicit and auditable.
- Mapped labels pass D2 validation — no path bypasses `begin_upload`'s
  acceptance enforcement.
- The binding's CI credential is stored **hashed only** and never logged;
  binding/credential CRUD and rotation are audited with actor attribution
  (maintainers and staff per D6(c) as amended).
- Attestation fields are recorded **claims, not cryptographic proof**; the
  binding/allow-rule checks [08](08-minimal-publish-credential-cutover.md)
  enforces apply to those claims — `--version` never alters them.
- Once 14 lands, mapping resolution must never widen its protected-ref
  boundary/gate (coordination note repeated there).

## Rollback

Revert the commits; reset development state per the expectation above.
**Fail-closed note (standing rule 1):** this plan's stores are additive, but
once [08](08-minimal-publish-credential-cutover.md)'s cutover enforces
**against** them, reverting this plan would remove the binding/allow-rule
data the guards read — prohibited while publish routes remain available.
The rollback is then rule-1 shaped: **retain the guard-readable schema
commits** (revert only non-guard changes), or **stop the publish routes
first**, revert, and **prove** with the negative tests that a
missing/mismatched binding still hard-rejects and an unmatched allow-rule
ref still publishes nothing. Partial rollback states never widen access;
the reset is never the protection.

## Testing plan

**Ordering note (state-aware):** the mapped/unmapped publish, recording,
and unsafe/reserved-label storage cases exercise the publication path under
whichever credential model is live at execution — before
[08](08-minimal-publish-credential-cutover.md) the legacy pair, after it the
cutover pair; the recorded run states which applied. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering
contract).

**Service/unit level (this plan's own landing — helpers, stores, recording;
endpoint enforcement is [08](08-minimal-publish-credential-cutover.md)'s
landing matrix, never this plan's):**

- Unit: a mapped branch and a mapped tag resolve to their labels; an unmapped
  ref publishes under the verbatim source constant (never mapping-rejected);
  rule CRUD is audited per mutation; a non-maintainer identity is rejected
  fail-closed on rule CRUD (the M8 tier via
  [07](07-operation-authorization-enforcement.md)'s table, enforced at this
  mutation's own landing).
- Unit: an explicit `--version` override wins over the mapping's **label
  selection only** — it never sets or alters the recorded source-ref
  identity/binding/claims. **Distinct-override case (required):** an
  override label *different from the attested ref* records provenance from
  the **attested** binding + ref claims (never from the override) while the
  servable label is the override — the recorded source is exact, never
  mislabeled. (An override from an *unauthorized* ref being hard-rejected is
  endpoint enforcement — asserted in 08's matrix, not here.)
- Unit (allow-rule helper semantics): unset rule → nothing blocked; a
  failing ref → the helper reports reject (hard-reject semantics per D6 ②);
  the rule is independent of visibility/enablement (an accepted publish
  still starts disabled per D2 rule 1).
- Unit: every mapped label passes D2 acceptance — labels are admitted at
  publish; unsafe/reserved mapped labels store but cannot enable without a
  safe alias (asserted at the enable boundary).
- Unit: a mapping-resolved publish records the source-ref identity (ref type
  and ref name), the binding, and the self-reported claims on the
  publication/session — the version's **single authoritative source record**
  — retrievable by 16's consumers; the CI credential is stored hashed and
  never logged; a same-source new commit records as an ordinary replacement;
  a source-mismatch replacement is **recorded as requiring approval** (the
  approval gate itself is 08's endpoint enforcement).
- `uv run pytest tests/unit` green.

## Acceptance criteria

- [ ] Branch/tag names map to served version labels via stored, audited,
      project-scoped rules, applied at publish time; unmapped refs default
      to the verbatim source constant (label selection, never authorization).
- [ ] The optional source-ref allow-rule helper applies at acceptance only
      (unset = nothing blocked; failing ref = hard-reject semantics),
      independent of visibility/enablement — and an unset allow-rule never
      relaxes [14](14-publish-triggers-on-merge-and-tag.md)'s credential
      scoping (an unprotected ref receives no publish credentials either
      way).
- [ ] Mapping-rule and allow-rule CRUD is maintainer+staff tier per D6(c) as
      amended (fail-closed for other identities), audited per mutation.
- [ ] Unmapped refs publish under the verbatim source constant; the mapping
      layer never rejects refs (rejection = 14's boundary or the allow-rule
      only).
- [ ] An explicit `--version` override wins over the mapping's label
      selection only — it invents no provenance: with an override
      **distinct from the attested ref**, the recorded source record is the
      publish's attested binding + ref claims exactly (never mislabeled by
      the override), and the override never bypasses source authorization,
      enablement, or collision rules.
- [ ] A mapping-resolved publish records its source-ref identity (ref type
      and ref name), authorised-repository binding, and self-reported claims
      as publication metadata — the **single authoritative source record**
      (no dual authoritative refs; a resolved/overridden label is never
      provenance) — the identity 16 consumes; the binding's CI credential is
      stored hashed.
- [ ] Same-source re-publish records as an ordinary replacement; a
      source-mismatch replacement is recorded as approval-gated (the
      endpoint gate and the provenance update are
      [08](08-minimal-publish-credential-cutover.md)'s matrix); ①/②
      violations are never approval-overridable (policy fixed).
- [ ] No mapped label bypasses D2's acceptance and enablement rules (unsafe/
      reserved names require a safe alias to enable).
- [ ] `uv run pytest` is green.

## Validation evidence to attach on execution

D2's and D6's resolutions (linked, as amended); the rule-shape, fallback,
binding-store, and credential-storage decision records; CI run link.
