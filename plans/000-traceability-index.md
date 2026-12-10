# 000 — Traceability Index

Exhaustive, bidirectional coverage map between
[`REQUIREMENTS_ASSESSMENT.md`](../REQUIREMENTS_ASSESSMENT.md) (19 requirement
rows, 4 risks, 6 recommendations, 5 open decisions, 6 validation gaps), the
derived decision `D6`, the greenfield directive items `GD-1..3`, and the 35
artifacts in this directory (README, this index, 6 decision records, 27 plans).
Nothing from the assessment is unmapped; nothing is mapped that does not exist.

Status column meaning: **Partial/Missing** = the requirement's current state per
the assessment; artifact status is always `Proposed — not implemented` (plans)
or `DECIDED — not implemented` (decisions; owner: Michael P). Gate annotations
below read **aligned with D\<n\>**: the named record is `DECIDED — not
implemented` and the plan's text consumes its resolution (applied in the
plans-alignment update; no plan is thereby approved for execution). Anchor
column cites the assessment's evidence, re-verified
against the live tree at branch `postgres-django` @ `133a78f`.

## 1. Requirements (19 rows)

| ID | Requirement (assessment wording, abbreviated) | Assessment verdict | Evidence anchor (verified) | Home(s) |
|---|---|---|---|---|
| SV-1 | Serve HTML on approved paths — no completed/enabled publication check; matching object under a claimed root serves directly | Partial | `server.py:310–337` (catch-all fetches without publication-state check); `tests/unit/test_serving.py:13–65` | [01](01-serving-publication-gating-and-version-enablement.md) |
| SV-2 | Serve PDF when PDF generation is enabled | Partial | `scripts/publish.py:89–101` (arbitrary build files); `server.py:154–165` (media-type inference); `docs/Makefile:163–179` (PDF target); `.github/workflows/publish-docs.yaml:33–56` (dirhtml-only) | [11](11-pdf-publishing-and-serving.md) (serving/media checks state-aware — explicit enablement once 01 lands; publishes outside the window) |
| SV-3 | Switch between alternate versions | Partial | `server.py:284–302` (versions API); `docs/_templates/header.html` (no version control) | [09](09-reader-version-switcher.md) (dep 08 — effective-name links consume its landed mapping) |
| SV-4 | Designate a default version; redirect the project root to it | Missing | `models.py:34–49` (no default-version field); `tests/unit/test_serving.py:56–60` | [06](06-default-version-and-root-redirect.md) (aligned with [D4](decisions/D4-default-language-selection.md) and [D3](decisions/D3-latest-stable-definition.md); deps D3, D4, 08) |
| SV-5 | Set a versioning schema | Missing | `models.py:34–49,75–92`; `scripts/publish.py:64–68` | [08](08-versioning-schema-and-ordering.md) (aligned with [D2](decisions/D2-versioning-schema-and-precedence.md); deps D2, 01, 02) |
| SV-6 | Show a non-default-version banner, with an off switch | Missing | `server.py:154–165,310–337` (stored HTML served without insertion) | [10](10-non-default-version-banner.md) (aligned with [D3](decisions/D3-latest-stable-definition.md); dep 06) |
| SC-1 | Easy, secure setup; only authorized teams/projects create or modify projects | Partial | `server.py:210–245`; `services.py:202–241` (`_claim_root`); first token holder claims any unclaimed root | [03](03-project-ownership-and-maintainer-model.md) (aligned with [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)), [04](04-claim-authorization-and-approved-paths.md) (aligned with [D1](decisions/D1-approved-paths.md) — dashboard-only claims, nested claims staff-only; deps D1, 03) |
| SC-2 | Enable or disable served versions | Missing | `models.py:75–92` (no enabled flag); `admin.py:142–195`; `server.py:323–337` | [01](01-serving-publication-gating-and-version-enablement.md) |
| SC-3 | Map branches or tags to served versions | Partial | `scripts/publish.py:64–68,213–217` (tag name or `latest`; `--version` accepted; no stored mapping) | [12](12-branch-tag-version-mapping.md) (aligned with [D2](decisions/D2-versioning-schema-and-precedence.md); dep 08) |
| SC-4 | Move projects to another path | Implemented within the service | `tests/unit/test_root_migration.py:65–105`; external ingress untested | [19](19-path-move-preservation-and-ingress-validation.md) (preservation), [24](24-ingress-cdn-validation.md) (external validation; dep 19) |
| SC-5 | Add redirects above one version | Partial | `services.py:857–892` (exact/prefix redirects); `services.py:793–835` (root-shadow guard blocks root-level sources) | [07](07-redirects-above-one-version.md) |
| SC-6 | Limit control to relevant contributors; add teams and individuals as maintainers | Missing | `models.py:34–73`; `admin.py:71–140` | [03](03-project-ownership-and-maintainer-model.md) (model; aligned with [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)), [05](05-project-modification-authorization.md) (enforcement — **including the D6 credential cutover at both publish endpoints**; aligned with [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md); deps D6, 03, 04, 12 — deploys with 04 as one coupled release) |
| PB-1 | Successful merge to a configured branch or tag automatically updates docs | Partial | `.github/workflows/publish-docs.yaml:3–14,33–56` (dispatch-only); `.github/workflows/test.yaml:3–7` (main-push is not a docs trigger) | [13](13-publish-triggers-on-merge-and-tag.md) (dep 05 — trigger automation lands only after the credential cutover and authorization enforcement it wires credentials for) |
| PB-2 | Detailed transition steps: Actions, secrets, RTD environment variables | Partial | `docs/how-to/publish-documentation.rst:4–56` (variables/secrets/manual procedure; no RTD migration walkthrough or env-var mapping); `.readthedocs.yaml` still configured | [18](18-transition-guide-rtd-migration.md) (guide), [27](27-readthedocs-deconfiguration.md) (this repo's RTD config) |
| PB-3 | Rapid serving of new builds | Unverified; consistency risk | `services.py:303–314` (`_publication_key_prefix`); presign section of `begin_upload` (`services.py:315–407`, presign at `:389–399`); `server.py:323–337`; `HA_PRODUCTION_ASSESSMENT.md:33–38` | [02](02-atomic-publication-content-switch.md) (consistency; dep 01), [D5](decisions/D5-rapid-serving-latency-target.md) (measurement-first policy), [25](25-latency-benchmark.md) (benchmark; aligned with [D5](decisions/D5-rapid-serving-latency-target.md)) |
| PB-4 | Multiple projects in one repository | Partial | `models.py:34–49`; `scripts/publish.py:201–212` (`--root-path`/`--build-dir`); workflow builds one fixed source (`publish-docs.yaml:36–56`) | [16](16-multi-project-repository-publishing.md) (dep 05 — exclusively post-group: added credentials enter only 05's proven environment boundary) |
| PB-5 | Custom build commands | Partial | `scripts/publish.py:201–206` (any pre-run builder via `--build-dir`); `publish-docs.yaml:36–37` (hard-coded Sphinx command) | [17](17-custom-build-commands.md) (dep 05 — exclusively post-group: the custom-build job runs only inside 05's proven environment boundary) |
| PB-6 | Regex-select new branches or tags | Missing | `.github/workflows/publish-docs.yaml:3–14`; `scripts/publish.py:64–68` | [14](14-regex-branch-tag-discovery.md) (deps 12, 13 — transitively aligned with D2 (DECIDED) through 12; no pre-12 fallback by design) |
| PB-7 | Automatically disable a superseded branch/tag when a higher version deploys | Missing | `models.py:75–92`; `services.py:577–595` (no enablement state, branch/tag identity, or precedence rule) | [15](15-superseded-version-auto-disable.md) (aligned with [D2](decisions/D2-versioning-schema-and-precedence.md); deps 01, 06, 12, 14) |

## 2. Risks (RK-1..4)

| ID | Risk (assessment wording, abbreviated) | Home(s) |
|---|---|---|
| RK-1 | Publication metadata is not a serving gate — a future "disable version" control would be ineffective unless serving enforces it | [01](01-serving-publication-gating-and-version-enablement.md) |
| RK-2 | Finalize is not a live-content switch — files upload to the live prefix first; interrupted replacement builds expose mixed content | [02](02-atomic-publication-content-switch.md) (dep 01) |
| RK-3 | Project-level authorization needs a separate design — a shared project secret cannot identify which team or individual made a change | [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md), [03](03-project-ownership-and-maintainer-model.md) (aligned with [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)), [04](04-claim-authorization-and-approved-paths.md) (aligned with [D1](decisions/D1-approved-paths.md) — dashboard-only claims, nested claims staff-only; deps D1, 03), [05](05-project-modification-authorization.md) (aligned with [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md); deps D6, 03, 04, 12 — owns the legacy-`project_secret` cutover: bearer + repo-scoped CI secret at both publish endpoints, legacy secret rejected; every old-secret use (existing-project auth, nested-root ancestor check, claim machinery, admin rotation) removed or replaced) |
| RK-4 | Default-version URLs need an explicit language decision — the default layout includes both language and version; the requirement's root-to-default example does not say how to choose a language | [06](06-default-version-and-root-redirect.md) (aligned with [D4](decisions/D4-default-language-selection.md)), [D4](decisions/D4-default-language-selection.md) |

## 3. Recommendations (RC-1..6)

| ID | Recommendation (assessment ordering) | Home(s) |
|---|---|---|
| RC-1 | Define project ownership and per-project maintainer permissions, including who may claim a root | [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md), [03](03-project-ownership-and-maintainer-model.md) (aligned with [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md)), [04](04-claim-authorization-and-approved-paths.md) (aligned with [D1](decisions/D1-approved-paths.md) — dashboard-only claims, nested claims staff-only; deps D1, 03), [05](05-project-modification-authorization.md) (aligned with [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md); deps D6, 03, 04, 12) |
| RC-2 | Make serving depend on completed, enabled publications; add reversible per-version enablement | [01](01-serving-publication-gating-and-version-enablement.md) |
| RC-3 | Add default-version and stable-version policy, root redirects, a version switcher, and the configurable banner | [06](06-default-version-and-root-redirect.md) (aligned with [D4](decisions/D4-default-language-selection.md)), [07](07-redirects-above-one-version.md), [08](08-versioning-schema-and-ordering.md) (aligned with [D2](decisions/D2-versioning-schema-and-precedence.md); dep 01), [09](09-reader-version-switcher.md), [10](10-non-default-version-banner.md) (aligned with [D3](decisions/D3-latest-stable-definition.md); dep 06) |
| RC-4 | Make publication of replacement builds an atomic content switch before relying on rapid visibility or adding a cache | [02](02-atomic-publication-content-switch.md) (dep 01) |
| RC-5 | Add configurable branch/tag mappings and successful-build publish triggers; then regex discovery and superseded-version policy | [12](12-branch-tag-version-mapping.md) (aligned with [D2](decisions/D2-versioning-schema-and-precedence.md); dep 08), [13](13-publish-triggers-on-merge-and-tag.md) (dep 05), [14](14-regex-branch-tag-discovery.md) (deps 12, 13), [15](15-superseded-version-auto-disable.md) (aligned with [D2](decisions/D2-versioning-schema-and-precedence.md); deps 01, 06, 12, 14) |
| RC-6 | Extend the supplied workflow and transition guide for custom builders, multiple projects, PDFs, and migration from RTD | [11](11-pdf-publishing-and-serving.md), [16](16-multi-project-repository-publishing.md), [17](17-custom-build-commands.md), [18](18-transition-guide-rtd-migration.md) |

## 4. Open decisions (OD-1..5 → D1..D5; derived D6)

All six decision records are **DECIDED — not implemented** (owner: Michael P).
The "Blocks" column below names the plans that consume each record's
resolution; those plans were aligned in the plans-alignment update (no plan is
thereby approved for execution).

| ID | Open question (assessment "Limitations and Open Questions") | Decision record | Blocks |
|---|---|---|---|
| OD-1 | Product decision for "approved paths" (D1 also decides the `_registry` reserved-segment disposition — **retained as defense-in-depth**; [26](26-legacy-registry-importer-removal.md) changes nothing about it) | [D1-approved-paths](decisions/D1-approved-paths.md) | [04](04-claim-authorization-and-approved-paths.md) |
| OD-2 | Versioning schema and precedence rules | [D2-versioning-schema-and-precedence](decisions/D2-versioning-schema-and-precedence.md) | [08](08-versioning-schema-and-ordering.md), [12](12-branch-tag-version-mapping.md), [15](15-superseded-version-auto-disable.md) |
| OD-3 | Definition of "latest stable" | [D3-latest-stable-definition](decisions/D3-latest-stable-definition.md) | [10](10-non-default-version-banner.md) |
| OD-4 | Default language selection | [D4-default-language-selection](decisions/D4-default-language-selection.md) | [06](06-default-version-and-root-redirect.md) |
| OD-5 | What "rapid" means in measurable terms | [D5-rapid-serving-latency-target](decisions/D5-rapid-serving-latency-target.md) | [25](25-latency-benchmark.md) |
| (derived) | Contributor/team identity policy: representation of individuals/teams, attribution at publish time (the shared secret cannot attribute), who grants maintainer status | [D6-project-ownership-and-contributor-identity-policy](decisions/D6-project-ownership-and-contributor-identity-policy.md) — *derived from RK-3/RC-1* | [03](03-project-ownership-and-maintainer-model.md), [05](05-project-modification-authorization.md) (and 04 via its dependency on 03) |

## 5. Validation gaps (VG-1..6)

| ID | Gap (assessment "Limitations": "I did not run …") | Home(s) |
|---|---|---|
| VG-1 | The PostgreSQL-specific claim-concurrency test was skipped (local run used the SQLite fallback) | [20](20-postgresql-claim-concurrency-test-verification.md) |
| VG-2 | Juju integration tests were not run | [21](21-juju-integration-validation.md) (publishes via the suite — before-group or after-group, never inside the window; executes 05's migrated suite post-cutover — recorded state-aware, never a fabricated pass) |
| VG-3 | GitHub Actions were not exercised | [22](22-github-actions-publish-validation.md) |
| VG-4 | A PDF publish was not validated | [23](23-pdf-publish-validation.md) (dep 11; state-aware — explicit enablement before the PDF serve/media checks once 01 lands) |
| VG-5 | External ingress/CDN was not validated | [19](19-path-move-preservation-and-ingress-validation.md) (runbook, co-owner), [24](24-ingress-cdn-validation.md) (execution; dep 19) |
| VG-6 | No latency benchmark was run | [25](25-latency-benchmark.md) (aligned with [D5](decisions/D5-rapid-serving-latency-target.md)) |

## 6. Greenfield directive items (GD-1..3)

| ID | Directive item (from the user clarification) | Home(s) |
|---|---|---|
| GD-1 | Remove the verified-obsolete legacy-registry importer stack | [26](26-legacy-registry-importer-removal.md) |
| GD-2 | Deconfigure Read the Docs for this repository (verify-then-remove) | [27](27-readthedocs-deconfiguration.md) |
| GD-3 | No-backward-compatibility / development-reset rule | [01](01-serving-publication-gating-and-version-enablement.md), [02](02-atomic-publication-content-switch.md), [26](26-legacy-registry-importer-removal.md) — plus the plan-template rule: every schema-bearing plan carries the verbatim reset paragraph in its *Data model change & development-reset expectation* section (currently `03`, `04`, `05`, `06`, `08`, `10`, `12`, `14`, `15`), and the contract's exclusion clause in `01`/`02` |

## 7. Reverse index (artifact → items)

| Artifact | Items homed |
|---|---|
| [README](README.md) | templates, ID scheme, standing rules, contract v4 (canonical text), reset paragraph (canonical text) |
| [000](000-traceability-index.md) | this map |
| [D1](decisions/D1-approved-paths.md) | OD-1 (blocks 04) |
| [D2](decisions/D2-versioning-schema-and-precedence.md) | OD-2 (blocks 08, 12, 15) |
| [D3](decisions/D3-latest-stable-definition.md) | OD-3 (blocks 10) |
| [D4](decisions/D4-default-language-selection.md) | OD-4 (blocks 06) |
| [D5](decisions/D5-rapid-serving-latency-target.md) | OD-5 (blocks 25) |
| [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md) | RK-3, RC-1 (derived; blocks 03, 05) |
| [01](01-serving-publication-gating-and-version-enablement.md) | SV-1, SC-2, RK-1, RC-2, GD-3; contract v4 owner |
| [02](02-atomic-publication-content-switch.md) | RK-2, PB-3 (consistency half), RC-4, GD-3 |
| [03](03-project-ownership-and-maintainer-model.md) | SC-6 (model half), SC-1 (foundation), RK-3, RC-1 |
| [04](04-claim-authorization-and-approved-paths.md) | SC-1, RK-3, RC-1 |
| [05](05-project-modification-authorization.md) | SC-6 (enforcement), RK-3, RC-1; **D6 credential cutover owner** |
| [06](06-default-version-and-root-redirect.md) | SV-4, RK-4, RC-3 (part) |
| [07](07-redirects-above-one-version.md) | SC-5, RC-3 (part) |
| [08](08-versioning-schema-and-ordering.md) | SV-5, RC-3 (part) |
| [09](09-reader-version-switcher.md) (dep 08 — effective-name links consume its landed mapping) | SV-3, RC-3 (part) |
| [10](10-non-default-version-banner.md) | SV-6, RC-3 (part) |
| [11](11-pdf-publishing-and-serving.md) (state-aware serving checks; publishes outside the window) | SV-2, RC-6 (part) |
| [12](12-branch-tag-version-mapping.md) | SC-3, RC-5 (part); D6 binding/credential data model |
| [13](13-publish-triggers-on-merge-and-tag.md) | PB-1, RC-5 (part) |
| [14](14-regex-branch-tag-discovery.md) | PB-6, RC-5 (part) |
| [15](15-superseded-version-auto-disable.md) | PB-7, RC-5 (part) |
| [16](16-multi-project-repository-publishing.md) (dep 05 — exclusively post-group: added credentials enter only 05's proven environment boundary) | PB-4, RC-6 (part) |
| [17](17-custom-build-commands.md) (dep 05 — exclusively post-group) | PB-5, RC-6 (part) |
| [18](18-transition-guide-rtd-migration.md) | PB-2 (guide half), RC-6 (part) |
| [19](19-path-move-preservation-and-ingress-validation.md) | SC-4 (preservation), VG-5 (runbook, co-owner) |
| [20](20-postgresql-claim-concurrency-test-verification.md) | VG-1 |
| [21](21-juju-integration-validation.md) (publishes via the suite; executes 05's migrated suite post-cutover) | VG-2 |
| [22](22-github-actions-publish-validation.md) | VG-3 |
| [23](23-pdf-publish-validation.md) (state-aware enablement before serve/media checks) | VG-4 |
| [24](24-ingress-cdn-validation.md) | VG-5 (execution) |
| [25](25-latency-benchmark.md) | VG-6, PB-3 (latency half) |
| [26](26-legacy-registry-importer-removal.md) | GD-1, GD-3 |
| [27](27-readthedocs-deconfiguration.md) | GD-2, PB-2 (this repo's RTD config) |

## Coverage self-check

- 19 requirement rows + 4 risks + 6 recommendations + 5 assessment open
  decisions + 1 derived decision + 6 validation gaps + 3 greenfield directive
  items — every one maps to ≥1 existing artifact; every referenced artifact
  exists at the paths above.
- Bidirectional: each plan's *Traceability* section back-references exactly the
  IDs listed here; each decision record's *Blocks* list matches the "Blocks"
  column above.
- Hard-dependency edges (see [README](README.md)) form a semantic DAG over
  the 33 templated artifacts; every referenced ID exists; no cycles. The
  README's rollout contract (the `{04, 05}` deployment group and the window
  constraint) is an **operational release rule**, not DAG edges; the
  external validator checks mechanical consistency only (IDs, acyclicity,
  README↔per-plan agreement, group priors, classification sync) — it does
  not prove landing-criteria executability.
