# 000 — Traceability Index

Exhaustive, bidirectional coverage map between
[`updated-requirements.md`](../updated-requirements.md) (the **sole
requirements authority**: 61 checkbox items — 43 Core / 13 High value /
5 Long term), the seven decision records `D1`–`D7` (policy, not requirement
homes), and the 51 artifacts in this directory (README, this index, 42
plans). Nothing from the requirements is unmapped; nothing is mapped that
does not exist. **The 61 updated-requirement IDs are the primary traceability
currency.**

Status column meaning: artifact status is always `Proposed — not
implemented` (plans) or `DECIDED — not implemented` / `PROPOSED — resolution
drafted` (decisions; owner: Michael P; amendments carry the §4.3 revision
banner — pending owner approval). **No entry below implies any artifact is
implemented or approved for execution.**

The **old** assessment basis of the previous planning generation is a
**deleted working-tree file** (committed deletion); every historical mention
in this set is anchored to its git state at `133a78f` and never live-linked
(A19).

## 1. Requirements (61 rows — the primary map)

Tier tags: **Core / High value / Long term** (the source sections). Type
tags: **E** = Engineering, **D** = Documentation, **O** = Operations,
**V** = Validation (combined as applicable).

| ID | Requirement (abbreviated) | Tier | Home plan(s) | Type |
|---|---|---|---|---|
| CORE-FUNC-1 | Serve HTML on specified paths on configured domains (six named) — **public projects retain the shared-host path layouts; each login-protected project is served from a dedicated origin no other project's content shares (the owner-approved dedicated-origins ruling, D7/41)** | Core | [01](01-serving-publication-gating-and-version-enablement.md), [02](02-atomic-publication-content-switch.md), [24](24-tls-and-external-ingress-posture.md), [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md), [31](31-ingress-and-cdn-validation.md) ([41](41-read-access-gating-login-required-projects.md) gated-origin refinement) | E+D+V |
| CORE-FUNC-2 | Serving content produced by the Canonical Sphinx Stack | Core | [01](01-serving-publication-gating-and-version-enablement.md), [02](02-atomic-publication-content-switch.md), [34](34-github-actions-publish-validation.md) | E+V |
| CORE-FUNC-3 | Serving per-documentation-set customisations | Core | [18](18-custom-build-commands.md), [11](11-reader-version-switcher.md) ([34](34-github-actions-publish-validation.md) supporting) | E |
| CORE-FUNC-4 | Documentation updates when source is updated (merge/tag, successful build) | Core | [14](14-publish-triggers-on-merge-and-tag.md), [05](05-branch-tag-version-mapping.md), [02](02-atomic-publication-content-switch.md), [16](16-superseded-version-auto-disable.md) ([01](01-serving-publication-gating-and-version-enablement.md), [33](33-juju-integration-validation.md) supporting) | E+V |
| CORE-FUNC-5 | Automatic "default" version if none configured (total over every nonempty public set) | Core | [09](09-default-version-marker-redirects-and-root-redirect.md) | E |
| CORE-FUNC-5a | Root paths redirect to the default version | Core | [09](09-default-version-marker-redirects-and-root-redirect.md) | E |
| CORE-FUNC-6 | Reader can see and select between versions | Core | [11](11-reader-version-switcher.md), [04](04-versioning-schema-and-ordering.md) ([01](01-serving-publication-gating-and-version-enablement.md) supporting) | E |
| CORE-FUNC-7 | Reader can easily see and download a PDF of the viewed version | Core | [13](13-pdf-publishing-serving-and-reader-affordance.md), [35](35-pdf-publish-validation.md) | E+V |
| CORE-CONF-1 | A maintainer can easily register a new project on a specific path | Core | [06](06-project-registration-and-approval-flow.md), [03](03-project-ownership-and-maintainer-model.md), [08](08-minimal-publish-credential-cutover.md) | E |
| CORE-CONF-1a | Conflicting projects prevented | Core | [06](06-project-registration-and-approval-flow.md), [08](08-minimal-publish-credential-cutover.md) (publish-path approval-boundary negatives), [10](10-redirects-above-one-version-maintainer-surface.md), [32](32-postgresql-claim-concurrency-test-verification.md) | E+V |
| CORE-CONF-2 | An admin must approve a new project and the path | Core | [06](06-project-registration-and-approval-flow.md) (machinery), [08](08-minimal-publish-credential-cutover.md) (enforcement) | E |
| CORE-CONF-3 | Connect a project to a specific Git repository | Core | [05](05-branch-tag-version-mapping.md), [07](07-operation-authorization-enforcement.md) | E |
| CORE-CONF-4 | Add versions by connecting a branch or tag | Core | [05](05-branch-tag-version-mapping.md), [14](14-publish-triggers-on-merge-and-tag.md), [15](15-regex-branch-tag-discovery.md), [04](04-versioning-schema-and-ordering.md) | E |
| CORE-CONF-5 | Disable versions to be served | Core | [01](01-serving-publication-gating-and-version-enablement.md), [07](07-operation-authorization-enforcement.md), [16](16-superseded-version-auto-disable.md) | E |
| CORE-CONF-6 | Alias versions from branch/tag names | Core | [04](04-versioning-schema-and-ordering.md), [05](05-branch-tag-version-mapping.md), [09](09-default-version-marker-redirects-and-root-redirect.md) | E |
| CORE-CONF-7 | Set the language/version schema | Core | [04](04-versioning-schema-and-ordering.md), [07](07-operation-authorization-enforcement.md), [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md) | E |
| CORE-CONF-8 | Multiple projects from one git repository | Core | [17](17-multi-project-repository-publishing.md), [05](05-branch-tag-version-mapping.md) | E |
| CORE-CONF-9 | Custom build process via Sphinx Stack supported processes | Core | [18](18-custom-build-commands.md), [13](13-pdf-publishing-serving-and-reader-affordance.md) | E |
| CORE-CONF-10 | One branch serving as a version's source in multiple projects | Core | [17](17-multi-project-repository-publishing.md), [05](05-branch-tag-version-mapping.md) | E |
| CORE-CONF-11 | Configure the "default" version | Core | [09](09-default-version-marker-redirects-and-root-redirect.md) | E |
| CORE-CONF-12 | Enable a PDF alongside HTML | Core | [13](13-pdf-publishing-serving-and-reader-affordance.md), [35](35-pdf-publish-validation.md) | E+V |
| CORE-CONF-13 | Easily add redirects to a project | Core | [10](10-redirects-above-one-version-maintainer-surface.md), [07](07-operation-authorization-enforcement.md) | E |
| CORE-CONF-13a | Version-disabled → new version redirect | Core | [10](10-redirects-above-one-version-maintainer-surface.md), [16](16-superseded-version-auto-disable.md), [01](01-serving-publication-gating-and-version-enablement.md) | E |
| CORE-CONF-13b | URL path-structure-change redirect | Core | [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md), [10](10-redirects-above-one-version-maintainer-surface.md), [07](07-operation-authorization-enforcement.md) | E |
| CORE-CONF-13c | Legacy redirects | Core | [22](22-transition-guide-rtd-migration.md), [10](10-redirects-above-one-version-maintainer-surface.md) | D+E |
| CORE-AC-1 | Only specified maintainers can maintain each project | Core | [03](03-project-ownership-and-maintainer-model.md), [07](07-operation-authorization-enforcement.md) | E |
| CORE-AC-2 | Prevent unauthorized setup/configuration/modification | Core | [06](06-project-registration-and-approval-flow.md), [07](07-operation-authorization-enforcement.md), [08](08-minimal-publish-credential-cutover.md) ([03](03-project-ownership-and-maintainer-model.md) supporting) | E |
| CORE-AC-3 | A maintainer can add another maintainer | Core | [03](03-project-ownership-and-maintainer-model.md) | E |
| CORE-PERF-1 | Support 250 projects × 10 versions | Core | [38](38-capacity-validation-250-projects-10-versions.md) | V |
| CORE-PERF-2 | Builds picked up and processed within 15 minutes | Core | [14](14-publish-triggers-on-merge-and-tag.md), [36](36-build-ready-to-publicly-served-benchmark.md) ([02](02-atomic-publication-content-switch.md) supporting) | E+V |
| CORE-PERF-3 | New version configured and served within 30 minutes | Core | [05](05-branch-tag-version-mapping.md), [04](04-versioning-schema-and-ordering.md), [01](01-serving-publication-gating-and-version-enablement.md), [09](09-default-version-marker-redirects-and-root-redirect.md), [16](16-superseded-version-auto-disable.md), [37](37-configuration-span-exercise.md) ([02](02-atomic-publication-content-switch.md) supporting) | E+V |
| CORE-REL-1 | The system checks and verifies what it serves | Core | [01](01-serving-publication-gating-and-version-enablement.md), [02](02-atomic-publication-content-switch.md), [29](29-serving-integrity-reconciliation.md) | E |
| CORE-REL-2 | The system can fall back to a previous state | Core | [01](01-serving-publication-gating-and-version-enablement.md), [02](02-atomic-publication-content-switch.md), [16](16-superseded-version-auto-disable.md), [19](19-build-level-rollback-primitive.md), [23](23-operator-recovery-and-fallback-runbook.md), [25](25-backup-and-restore.md) | E+D |
| CORE-REL-3 | The system is highly available | Core | [26](26-high-availability-topology.md) ([24](24-tls-and-external-ingress-posture.md), [25](25-backup-and-restore.md) supporting) | E+D |
| CORE-REL-4 | An admin can force a fall back to an unbroken state | Core | [23](23-operator-recovery-and-fallback-runbook.md) ([01](01-serving-publication-gating-and-version-enablement.md), [09](09-default-version-marker-redirects-and-root-redirect.md), [19](19-build-level-rollback-primitive.md) capabilities) | D+E |
| CORE-REL-5 | Logs and observability accessible to admins | Core | [03](03-project-ownership-and-maintainer-model.md), [07](07-operation-authorization-enforcement.md), [27](27-instrumentation-logs-metrics-health.md) | E |
| CORE-REL-6 | Mattermost notifications when something is broken/unavailable | Core | [28](28-admin-alerting-to-mattermost.md) | E+D |
| CORE-SEC-1 | Secure way to connect to GitHub Actions-based builders | Core | [08](08-minimal-publish-credential-cutover.md), [14](14-publish-triggers-on-merge-and-tag.md), [05](05-branch-tag-version-mapping.md), [17](17-multi-project-repository-publishing.md), [34](34-github-actions-publish-validation.md) ([33](33-juju-integration-validation.md) supporting) | E+V |
| CORE-SEC-2 | Prevent unauthorized users from direct access | Core | [06](06-project-registration-and-approval-flow.md), [07](07-operation-authorization-enforcement.md), [08](08-minimal-publish-credential-cutover.md), [03](03-project-ownership-and-maintainer-model.md) | E |
| CORE-SEC-3 | Admin direct access needs authentication and authorization | Core | [06](06-project-registration-and-approval-flow.md), [07](07-operation-authorization-enforcement.md), [03](03-project-ownership-and-maintainer-model.md) | E |
| CORE-SEC-4 | Maintainer direct access needs authentication and authorization | Core | [03](03-project-ownership-and-maintainer-model.md), [07](07-operation-authorization-enforcement.md) | E |
| CORE-ACC-1 | Detailed documentation incl. transition steps | Core | [22](22-transition-guide-rtd-migration.md), [40](40-readthedocs-deconfiguration.md), [08](08-minimal-publish-credential-cutover.md) | D |
| CORE-ACC-2 | Easily accessed by authorised users | Core | [03](03-project-ownership-and-maintainer-model.md), [06](06-project-registration-and-approval-flow.md), [09](09-default-version-marker-redirects-and-root-redirect.md) | E+D |
| HV-FUNC-1 | Automation picks up branches/tags matching a regex | High value | [15](15-regex-branch-tag-discovery.md), [14](14-publish-triggers-on-merge-and-tag.md), [05](05-branch-tag-version-mapping.md) | E |
| HV-FUNC-2 | Automation can be set to disable superseded branches/tags | High value | [16](16-superseded-version-auto-disable.md) | E |
| HV-FUNC-3 | Contextual banner for non-latest/stable versions | High value | [12](12-non-default-version-banner.md), [09](09-default-version-marker-redirects-and-root-redirect.md), [04](04-versioning-schema-and-ordering.md) | E |
| HV-FUNC-3a | A maintainer can disable contextual banners | High value | [12](12-non-default-version-banner.md), [07](07-operation-authorization-enforcement.md) | E |
| HV-CONF-1 | Select a single version as `latest` and as `stable` | High value | [09](09-default-version-marker-redirects-and-root-redirect.md), [04](04-versioning-schema-and-ordering.md), [12](12-non-default-version-banner.md) | E |
| HV-CONF-1a | The system redirects latest/stable to the version selected | High value | [09](09-default-version-marker-redirects-and-root-redirect.md) | E |
| HV-CONF-2 | A maintainer can easily move a project | High value | [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md), [31](31-ingress-and-cdn-validation.md), [07](07-operation-authorization-enforcement.md) | E+V |
| HV-CONF-2a | E.g. `ubuntu.com/docs/<project>` → `ubuntu.com/<project>/docs/` | High value | [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md), [31](31-ingress-and-cdn-validation.md) | E+V |
| HV-CONF-3 | Automated serving of schema-matching new tags | High value | [15](15-regex-branch-tag-discovery.md), [14](14-publish-triggers-on-merge-and-tag.md), [05](05-branch-tag-version-mapping.md), [16](16-superseded-version-auto-disable.md), [04](04-versioning-schema-and-ordering.md) | E |
| HV-CONF-3a | Configure automated removal of superseded tags | High value | [16](16-superseded-version-auto-disable.md) | E |
| HV-CONF-3a1 | Prevent disabling older tags marked "stable" | High value | [16](16-superseded-version-auto-disable.md), [09](09-default-version-marker-redirects-and-root-redirect.md), [01](01-serving-publication-gating-and-version-enablement.md) | E |
| HV-REL-1 | A maintainer can refresh/retry a version from the system itself | High value | [20](20-maintainer-refresh-retry-surface.md) | E |
| HV-REL-2 | Maintainers notified when an update they maintain fails | High value | [21](21-maintainer-failure-notifications.md) | E |
| LT-1 | A project can require users to be logged in | Long term | [41](41-read-access-gating-login-required-projects.md) | E |
| LT-1a | Limit read access to Canonical Google accounts | Long term | [41](41-read-access-gating-login-required-projects.md) | E |
| LT-1b | Limit read access to Ubuntu SSO accounts | Long term | [41](41-read-access-gating-login-required-projects.md) | E |
| LT-1b1 | Maintainers configure which users have read access | Long term | [41](41-read-access-gating-login-required-projects.md) | E |
| LT-2 | PR previews for merge requests | Long term | [42](42-pr-preview-publishing-and-serving.md) | E |

**Map checks (recorded):** 61 rows — 43 Core, 13 High value, 5 Long term —
reconciling one-to-one, order-preserving, with the 61 parsed checkbox lines
of `updated-requirements.md` (48 top-level + 13 indented: lines 25, 32, 45,
46, 47, 91, 96, 98, 100, 101, 113, 114, 115). Every plan 01–42 appears at
least once across the map and the legacy cross-reference below, with the
**supporting** role labeled in-row wherever the plan is evidence or
foundation rather than the requirement's direct home (01 in
CORE-FUNC-4/6; 02 in CORE-PERF-2/3; 03 in CORE-AC-2; 24/25 in CORE-REL-3;
33 in CORE-FUNC-4/CORE-SEC-1; 34 in CORE-FUNC-3), 32 appearing as
validation evidence for CORE-CONF-1a, and one **directive-only** plan
(39 — GD-1, no updated-requirement row, labeled as such per the set's
artifact-inventory convention). A **supporting** marker never claims the
plan meets the full requirement — the direct home(s) are the row's
unmarked entries. No row is decision-only. **CORE-FUNC-1's layout note
(the owner-approved dedicated-origins ruling): public (non-gated)
projects retain the requirement's shared-host path layouts unchanged;
each login-protected project is served from a dedicated origin no other
project's content shares ([41](41-read-access-gating-login-required-projects.md)/[D7](decisions/D7-reader-identity-and-read-access-policy.md)) — an explicit, approved refinement of the
requirement's "on specified paths" for the gated class, with no change to
public paths.

## 2. Decision-consumption table (decisions are policy, not requirement homes)

| Record | Consumed by plans | Governs requirement rows |
|---|---|---|
| [D1](decisions/D1-approved-paths.md) (amended) | [06](06-project-registration-and-approval-flow.md), [08](08-minimal-publish-credential-cutover.md) | CORE-CONF-1/1a/2, CORE-AC-2, CORE-SEC-2/3 |
| [D2](decisions/D2-versioning-schema-and-precedence.md) (amended) | [04](04-versioning-schema-and-ordering.md), [05](05-branch-tag-version-mapping.md), [16](16-superseded-version-auto-disable.md) ([09](09-default-version-marker-redirects-and-root-redirect.md), [15](15-regex-branch-tag-discovery.md) via markers/consent) | CORE-CONF-4/5/6, CORE-FUNC-4/5, HV-FUNC-1/2, HV-CONF-1/3/3a/3a1 |
| [D3](decisions/D3-latest-stable-definition.md) (amended) | [09](09-default-version-marker-redirects-and-root-redirect.md), [12](12-non-default-version-banner.md) ([01](01-serving-publication-gating-and-version-enablement.md), [16](16-superseded-version-auto-disable.md) via pin protection) | CORE-FUNC-5/5a, CORE-CONF-11, HV-CONF-1/1a, HV-FUNC-3, HV-CONF-3a1 |
| [D4](decisions/D4-default-language-selection.md) (amended) | [09](09-default-version-marker-redirects-and-root-redirect.md) | CORE-FUNC-5a (language half), CORE-CONF-7 default layout |
| [D5](decisions/D5-rapid-serving-latency-target.md) (amended) | [36](36-build-ready-to-publicly-served-benchmark.md), [37](37-configuration-span-exercise.md) ([14](14-publish-triggers-on-merge-and-tag.md) timestamp hook) | CORE-PERF-2/3 |
| [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md) (amended) | [03](03-project-ownership-and-maintainer-model.md), [06](06-project-registration-and-approval-flow.md), [07](07-operation-authorization-enforcement.md), [08](08-minimal-publish-credential-cutover.md), [21](21-maintainer-failure-notifications.md) ([10](10-redirects-above-one-version-maintainer-surface.md), [05](05-branch-tag-version-mapping.md), [17](17-multi-project-repository-publishing.md) via bindings) | CORE-AC-1/2/3, CORE-SEC-1/2/4, CORE-CONF-3, CORE-REL-5, CORE-ACC-2, HV-REL-2 |
| [D7](decisions/D7-reader-identity-and-read-access-policy.md) (new) | [41](41-read-access-gating-login-required-projects.md), [42](42-pr-preview-publishing-and-serving.md) | LT-1/1a/1b/1b1, LT-2 |

## 3. Lineage map (normative — old → new, per-file action recorded honestly)

Actions: **keep** = same file, amended; **rename** = renumbered + amended;
**split** = old file decomposed into multiple new plans, old file retired;
**create** = new plan; **fold + remove** = scope folded into another plan's
landing, no file created. Old plan 04 splits into 06 (claim/approval
machinery) and 08 (publish-path consequence); old plan 05 splits into 07
(authorization) and 08 (cutover incl. its essential docs/fixtures/suites).
Every renamed plan carries "formerly plan NN"; every split plan carries
"supersedes the named scope of old plan NN". **The removed revision-2
plans 09/10 (separate credential-docs cutover and integration-suite
migration) are recorded as folded into 08** (their artifacts are essential
to the cutover's own completion, so they are 08's landing scope; no
independently useful residual remained).

| New | Old | Action | Title (short) | Type |
|---|---|---|---|---|
| 01 | 01 | keep+amend | Serving publication gating and version enablement | Engineering |
| 02 | 02 | keep+amend | Atomic publication content switch | Engineering |
| 03 | 03 | keep+amend | Project ownership and maintainer model | Engineering |
| 04 | 08 | rename+amend | Versioning schema and ordering | Engineering |
| 05 | 12 | rename+amend | Branch/tag → version mapping (+ binding/credential store) | Engineering |
| 06 | 04 (part) | split+create | Project registration and approval flow (preparatory, inert) | Engineering (additive, inert) |
| 07 | 05 (part) | split+create | Operation-authorization enforcement | Engineering |
| 08 | 04+05 (part) | split+create | Minimal publish-credential cutover | Engineering (minimal security switch) |
| — | 05 (docs/fixture parts) | fold into 08 + remove | (no file — essential scope lands with 08) | — |
| 09 | 06 | rename+amend | Default version, marker redirects and root redirect | Engineering |
| 10 | 07 | rename+amend | Redirects above one version (maintainer surface) | Engineering |
| 11 | 09 | rename | Reader version switcher | Engineering |
| 12 | 10 | rename+amend | Non-default version banner with off switch | Engineering |
| 13 | 11 | rename+amend | PDF publishing, serving and reader affordance | Engineering |
| 14 | 13 | rename+amend | Publish triggers on merge and tag | Engineering |
| 15 | 14 | rename+amend | Regex branch/tag discovery | Engineering |
| 16 | 15 | rename+amend | Superseded-version auto-disable (+ configurability) | Engineering |
| 17 | 16 | rename+amend | Multi-project repository publishing | Engineering |
| 18 | 17 | rename+amend | Custom build commands | Engineering |
| 19 | — | create | Build-level rollback primitive | Engineering |
| 20 | — | create | Maintainer refresh/retry surface | Engineering |
| 21 | — | create | Maintainer failure notifications | Engineering |
| 22 | 18 | rename+amend | Transition guide: migrating from Read the Docs | Documentation |
| 23 | — | create | Operator recovery and fallback runbook | Documentation/operations |
| 24 | — | create | TLS and external ingress posture | Engineering + operations |
| 25 | — | create | Backup and restore | Engineering + operations |
| 26 | — | create | High-availability topology | Engineering + operations |
| 27 | — | create | Instrumentation: logs, metrics, health | Engineering |
| 28 | — | create | Admin alerting to Mattermost | Engineering + operations |
| 29 | — | create | Serving-integrity reconciliation | Engineering + operations |
| 30 | 19 | rename+amend | Path-move preservation charter and multi-domain ingress runbook | Engineering (charter) + documentation (runbook) |
| 31 | 24 | rename+amend | Ingress and CDN validation | Validation |
| 32 | 20 | rename+amend | PostgreSQL claim-concurrency test verification | Validation |
| 33 | 21 | rename+amend | Juju integration validation | Validation |
| 34 | 22 | rename+amend | GitHub Actions publish validation (+ Sphinx Stack acceptance) | Validation |
| 35 | 23 | rename+amend | PDF publish validation | Validation |
| 36 | 25 | rename+amend | Build-ready → publicly-served benchmark (15-minute gate) | Validation |
| 37 | — | create | Configuration-span exercise (30-minute gate) | Validation |
| 38 | — | create | Capacity validation: 250 projects × 10 versions | Validation |
| 39 | 26 | rename+amend | Legacy-registry importer stack removal | Engineering (removal) |
| 40 | 27 | rename+amend | Read the Docs deconfiguration | Engineering (deconfiguration) |
| 41 | — | create | Read-access gating: login-required projects | Engineering (Long term) |
| 42 | — | create | PR preview publishing and serving | Engineering (Long term) |

Decisions: **D1–D6 amended in place** (numbers stable; each carrying the
§4.3 revision banner — superseded clauses retained as annotated history);
**D7 new**. Structural: `README.md` and `000-traceability-index.md` rewritten.
**What disappeared and why (recorded honestly):** the former `{04, 05}`
coupled-landing mechanisms (group/window/hold/classification — decomposed
into 06/07/08); the revision-2 separate credential-docs and
integration-suite plans (folded into 08); the per-project notification
webhook override concept (eliminated by the §0.3 owner ruling); all
group/window annotations in the affected plan files (replaced by the
[README](README.md) ordering contract).

## 4. Legacy-ID cross-reference (historical only — deleted working-tree files; state at git `133a78f`)

The old assessment's item IDs are **not** requirement homes; they are
retained for historical cross-reference only, re-anchored to the deleted
files' git state at `133a78f` (never live-linked — A19).

| Legacy ID | Item (abbreviated) | New home(s) |
|---|---|---|
| SV-1 | Serving lacks publication-state check | [01](01-serving-publication-gating-and-version-enablement.md) |
| SV-2 | PDF serving (media type) | [13](13-pdf-publishing-serving-and-reader-affordance.md) |
| SV-3 | Version switcher | [11](11-reader-version-switcher.md) |
| SV-4 | Default version + root redirect | [09](09-default-version-marker-redirects-and-root-redirect.md) |
| SV-5 | Versioning schema | [04](04-versioning-schema-and-ordering.md) |
| SV-6 | Non-default banner | [12](12-non-default-version-banner.md) |
| SC-1 | Secure setup / registration control | [03](03-project-ownership-and-maintainer-model.md), [06](06-project-registration-and-approval-flow.md), [08](08-minimal-publish-credential-cutover.md) |
| SC-2 | Enable/disable served versions | [01](01-serving-publication-gating-and-version-enablement.md) |
| SC-3 | Branch/tag → version mapping | [05](05-branch-tag-version-mapping.md) |
| SC-4 | Move projects to another path | [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md), [31](31-ingress-and-cdn-validation.md) |
| SC-5 | Redirects above one version | [10](10-redirects-above-one-version-maintainer-surface.md) |
| SC-6 | Teams/individuals as maintainers | [03](03-project-ownership-and-maintainer-model.md), [07](07-operation-authorization-enforcement.md) |
| PB-1 | Automatic publish triggers | [14](14-publish-triggers-on-merge-and-tag.md) |
| PB-2 | Transition documentation | [22](22-transition-guide-rtd-migration.md), [40](40-readthedocs-deconfiguration.md) |
| PB-3 | Rapid serving (consistency + latency) | [02](02-atomic-publication-content-switch.md), [D5](decisions/D5-rapid-serving-latency-target.md), [36](36-build-ready-to-publicly-served-benchmark.md) |
| PB-4 | Multiple projects per repository | [17](17-multi-project-repository-publishing.md) |
| PB-5 | Custom build commands | [18](18-custom-build-commands.md) |
| PB-6 | Regex branch/tag discovery | [15](15-regex-branch-tag-discovery.md) |
| PB-7 | Superseded auto-disable | [16](16-superseded-version-auto-disable.md) |
| RK-1 | Publication metadata not a serving gate | [01](01-serving-publication-gating-and-version-enablement.md) |
| RK-2 | Finalize not a live-content switch | [02](02-atomic-publication-content-switch.md) |
| RK-3 | Project-level authorization design | [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md), [03](03-project-ownership-and-maintainer-model.md), [06](06-project-registration-and-approval-flow.md), [08](08-minimal-publish-credential-cutover.md) |
| RK-4 | Default-version language decision | [09](09-default-version-marker-redirects-and-root-redirect.md), [D4](decisions/D4-default-language-selection.md) |
| RC-1 | Define project ownership/claim authority | [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md), [03](03-project-ownership-and-maintainer-model.md), [06](06-project-registration-and-approval-flow.md), [07](07-operation-authorization-enforcement.md)/[08](08-minimal-publish-credential-cutover.md) |
| RC-2 | Serving depends on completed/enabled publications | [01](01-serving-publication-gating-and-version-enablement.md) |
| RC-3 | Default/stable policy, redirects, switcher, banner | [09](09-default-version-marker-redirects-and-root-redirect.md), [10](10-redirects-above-one-version-maintainer-surface.md), [04](04-versioning-schema-and-ordering.md), [11](11-reader-version-switcher.md), [12](12-non-default-version-banner.md) |
| RC-4 | Atomic content switch | [02](02-atomic-publication-content-switch.md) |
| RC-5 | Mappings, triggers, regex, supersession | [05](05-branch-tag-version-mapping.md), [14](14-publish-triggers-on-merge-and-tag.md), [15](15-regex-branch-tag-discovery.md), [16](16-superseded-version-auto-disable.md) |
| RC-6 | Workflow/guide extensions (PDF, multi-project, custom builds, migration) | [13](13-pdf-publishing-serving-and-reader-affordance.md), [17](17-multi-project-repository-publishing.md), [18](18-custom-build-commands.md), [22](22-transition-guide-rtd-migration.md) |
| OD-1..OD-5 | Open decisions → decision records | [D1](decisions/D1-approved-paths.md)–[D5](decisions/D5-rapid-serving-latency-target.md) (stable) |
| (derived) | Contributor-identity policy | [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md) |
| VG-1 | PostgreSQL claim-concurrency evidence | [32](32-postgresql-claim-concurrency-test-verification.md) |
| VG-2 | Juju integration evidence | [33](33-juju-integration-validation.md) |
| VG-3 | GitHub Actions evidence | [34](34-github-actions-publish-validation.md) |
| VG-4 | PDF publish evidence | [35](35-pdf-publish-validation.md) |
| VG-5 | External ingress/CDN evidence | [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md) (runbook), [31](31-ingress-and-cdn-validation.md) (execution) |
| VG-6 | Latency benchmark evidence | [36](36-build-ready-to-publicly-served-benchmark.md) |
| GD-1 | Legacy-registry importer stack removal | [39](39-legacy-registry-importer-stack-removal.md) |
| GD-2 | Read the Docs deconfiguration | [40](40-readthedocs-deconfiguration.md) |
| GD-3 | No-backward-compatibility / development-reset rule | [01](01-serving-publication-gating-and-version-enablement.md), [02](02-atomic-publication-content-switch.md), [39](39-legacy-registry-importer-stack-removal.md) — plus the plan-template rule (every schema-bearing plan carries the verbatim reset paragraph) |

## 5. Reverse index (artifact → items homed)

| Artifact | Items homed |
|---|---|
| [README](README.md) | templates, ID scheme, standing rules, contract v4 (canonical text), reset paragraph (canonical text), ordering/atomicity contract, design-gate inventory |
| [000](000-traceability-index.md) | this map |
| [D1](decisions/D1-approved-paths.md) | OD-1 (blocks 06, 08); CORE-CONF-1/1a/2 policy |
| [D2](decisions/D2-versioning-schema-and-precedence.md) | OD-2 (blocks 04, 05, 16; consumed by 09/15) |
| [D3](decisions/D3-latest-stable-definition.md) | OD-3 (blocks 09, 12; pin protection consumed by 01/16) |
| [D4](decisions/D4-default-language-selection.md) | OD-4 (blocks 09); language-fallback amendment (adversarial finding 5) |
| [D5](decisions/D5-rapid-serving-latency-target.md) | OD-5 (blocks 36, 37; hook consumed by 14) |
| [D6](decisions/D6-project-ownership-and-contributor-identity-policy.md) | RK-3, RC-1 (blocks 03, 06, 07, 08, 21; consumed by 10/05/17) |
| [D7](decisions/D7-reader-identity-and-read-access-policy.md) | LT cluster policy (blocks 41, 42) |
| [01](01-serving-publication-gating-and-version-enablement.md) | CORE-FUNC-1, CORE-FUNC-2, CORE-FUNC-4 (supporting), CORE-FUNC-6 (supporting), CORE-CONF-5, CORE-CONF-13a, CORE-PERF-3, CORE-REL-1, CORE-REL-2, CORE-REL-4, HV-CONF-3a1; SV-1, SC-2, RK-1, RC-2, GD-3; contract v4 owner |
| [02](02-atomic-publication-content-switch.md) | CORE-FUNC-1, CORE-FUNC-2, CORE-FUNC-4, CORE-PERF-2 (supporting), CORE-PERF-3 (supporting), CORE-REL-1, CORE-REL-2; RK-2, PB-3 (consistency), RC-4, GD-3 |
| [03](03-project-ownership-and-maintainer-model.md) | CORE-CONF-1, CORE-AC-1, CORE-AC-2 (supporting), CORE-AC-3, CORE-REL-5, CORE-SEC-2, CORE-SEC-3, CORE-SEC-4, CORE-ACC-2 |
| [04](04-versioning-schema-and-ordering.md) | CORE-FUNC-6, CORE-CONF-4, CORE-CONF-6, CORE-CONF-7, CORE-PERF-3, HV-FUNC-3, HV-CONF-1, HV-CONF-3; SV-5, RC-3 (part) |
| [05](05-branch-tag-version-mapping.md) | CORE-FUNC-4, CORE-CONF-3, CORE-CONF-4, CORE-CONF-6, CORE-CONF-8, CORE-CONF-10, CORE-PERF-3, CORE-SEC-1, HV-FUNC-1, HV-CONF-3; SC-3, RC-5 (part) |
| [06](06-project-registration-and-approval-flow.md) | CORE-CONF-1, CORE-CONF-1a, CORE-CONF-2, CORE-AC-2, CORE-SEC-2, CORE-SEC-3, CORE-ACC-2; SC-1's registration scope, RK-3, RC-1 |
| [07](07-operation-authorization-enforcement.md) | CORE-CONF-3, CORE-CONF-5, CORE-CONF-7, CORE-CONF-13, CORE-CONF-13b, CORE-AC-1, CORE-AC-2, CORE-REL-5, CORE-SEC-2, CORE-SEC-3, CORE-SEC-4, HV-FUNC-3a, HV-CONF-2 |
| [08](08-minimal-publish-credential-cutover.md) | CORE-CONF-1, CORE-CONF-1a, CORE-CONF-2, CORE-AC-2, CORE-SEC-1, CORE-SEC-2, CORE-ACC-1; RK-3 (cutover) |
| [09](09-default-version-marker-redirects-and-root-redirect.md) | CORE-FUNC-5, CORE-FUNC-5a, CORE-CONF-6, CORE-CONF-11, CORE-PERF-3, CORE-REL-4, CORE-ACC-2, HV-FUNC-3, HV-CONF-1, HV-CONF-1a, HV-CONF-3a1; SV-4, RK-4, RC-3 (part) |
| [10](10-redirects-above-one-version-maintainer-surface.md) | CORE-CONF-1a, CORE-CONF-13, CORE-CONF-13a, CORE-CONF-13b, CORE-CONF-13c; SC-5, RC-3 (part) |
| [11](11-reader-version-switcher.md) | CORE-FUNC-3, CORE-FUNC-6; SV-3, RC-3 (part) |
| [12](12-non-default-version-banner.md) | HV-FUNC-3, HV-FUNC-3a, HV-CONF-1; SV-6, RC-3 (part) |
| [13](13-pdf-publishing-serving-and-reader-affordance.md) | CORE-FUNC-7, CORE-CONF-9, CORE-CONF-12; SV-2, RC-6 (part) |
| [14](14-publish-triggers-on-merge-and-tag.md) | CORE-FUNC-4, CORE-CONF-4, CORE-PERF-2, CORE-SEC-1, HV-FUNC-1, HV-CONF-3; PB-1, RC-5 (part) |
| [15](15-regex-branch-tag-discovery.md) | CORE-CONF-4, HV-FUNC-1, HV-CONF-3; PB-6, RC-5 (part) |
| [16](16-superseded-version-auto-disable.md) | CORE-FUNC-4, CORE-CONF-5, CORE-CONF-13a, CORE-PERF-3, CORE-REL-2, HV-FUNC-2, HV-CONF-3, HV-CONF-3a, HV-CONF-3a1; PB-7, RC-5 (part) |
| [17](17-multi-project-repository-publishing.md) | CORE-CONF-8, CORE-CONF-10, CORE-SEC-1 |
| [18](18-custom-build-commands.md) | CORE-FUNC-3, CORE-CONF-9; PB-5, RC-6 (part) |
| [19](19-build-level-rollback-primitive.md) | CORE-REL-2, CORE-REL-4 |
| [20](20-maintainer-refresh-retry-surface.md) | HV-REL-1 |
| [21](21-maintainer-failure-notifications.md) | HV-REL-2 |
| [22](22-transition-guide-rtd-migration.md) | CORE-CONF-13c, CORE-ACC-1; PB-2 (guide), RC-6 (part) |
| [23](23-operator-recovery-and-fallback-runbook.md) | CORE-REL-2, CORE-REL-4 |
| [24](24-tls-and-external-ingress-posture.md) | CORE-FUNC-1, CORE-REL-3 (supporting) |
| [25](25-backup-and-restore.md) | CORE-REL-2, CORE-REL-3 (supporting) |
| [26](26-high-availability-topology.md) | CORE-REL-3 |
| [27](27-instrumentation-logs-metrics-health.md) | CORE-REL-5 |
| [28](28-admin-alerting-to-mattermost.md) | CORE-REL-6 |
| [29](29-serving-integrity-reconciliation.md) | CORE-REL-1 |
| [30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md) | CORE-FUNC-1, CORE-CONF-7, CORE-CONF-13b, HV-CONF-2, HV-CONF-2a; SC-4 (preservation), VG-5 (runbook co-owner) |
| [31](31-ingress-and-cdn-validation.md) | CORE-FUNC-1, HV-CONF-2, HV-CONF-2a; VG-5 (execution) |
| [32](32-postgresql-claim-concurrency-test-verification.md) | CORE-CONF-1a; VG-1 |
| [33](33-juju-integration-validation.md) | CORE-FUNC-4 (supporting), CORE-SEC-1 (supporting); VG-2 |
| [34](34-github-actions-publish-validation.md) | CORE-FUNC-2, CORE-FUNC-3 (supporting), CORE-SEC-1; VG-3 |
| [35](35-pdf-publish-validation.md) | CORE-FUNC-7, CORE-CONF-12; VG-4 |
| [36](36-build-ready-to-publicly-served-benchmark.md) | CORE-PERF-2; VG-6, PB-3 (latency half) |
| [37](37-configuration-span-exercise.md) | CORE-PERF-3 |
| [38](38-capacity-validation-250-projects-10-versions.md) | CORE-PERF-1 |
| [39](39-legacy-registry-importer-stack-removal.md) | GD-1, GD-3 (directive-only — no updated-requirement row; labeled as such) |
| [40](40-readthedocs-deconfiguration.md) | CORE-ACC-1 |
| [41](41-read-access-gating-login-required-projects.md) | CORE-FUNC-1 (gated-class layout refinement), LT-1, LT-1a, LT-1b, LT-1b1 |
| [42](42-pr-preview-publishing-and-serving.md) | LT-2 |

## Coverage self-check

- **61 requirement rows** — every one maps to ≥1 existing artifact; every
  referenced artifact exists at the paths above; tier tags match the source
  sections (43 Core / 13 High value / 5 Long term); type tags are
  E/D/O/V per the home plan's declared type.
- **51 artifacts** (README, this index, 7 decisions, 42 plans) — every one
  appears in the reverse index; **39 is directive-only work** (GD-1,
  labeled as such — no updated-requirement row); **supporting roles are
  labeled in-row** (01 in CORE-FUNC-4/6; 02 in CORE-PERF-2/3; 03 in
  CORE-AC-2; 24/25 in CORE-REL-3; 33 in CORE-FUNC-4/CORE-SEC-1; 34 in
  CORE-FUNC-3 — evidence or foundation, never claiming the full
  requirement; the direct home(s) are the row's unmarked entries); 32
  appears as validation evidence for CORE-CONF-1a; no requirement row is
  decision-only (§2's table governs that separation).
- **Bidirectional (validator-checked in all three directions):** every
  map-to-plan assignment appears in the assigned plan's *Traceability*
  (home or an explicit `supports` marker); every plan-*Traceability*
  requirement claim appears in the map row; the §5 reverse index agrees
  with the map row-for-row; each decision record's *Blocks* list matches
  §2's "Consumed by plans" column.
- **Lineage:** §3's map is complete over old IDs 01–27 and new IDs 01–42
  (one-to-many, many-to-one, and fold+remove recorded explicitly); every
  renamed/split plan carries its lineage line; zero stale numeric
  cross-references remain anywhere in the set (validated by the executor's
  DAG/lineage check).
- **Hard-dependency edges** (see [README](README.md)) form a semantic DAG
  over the templated artifacts; every referenced ID exists; no cycles;
  every hard dependency has a strictly smaller plan number; filename order
  is a valid topological order. The external validator checks mechanical
  consistency only (IDs, acyclicity, README-table↔per-plan **row-for-row
  agreement in both directions** — including the no-dependency list
  partition — the consumer→producer / measurement-anchor /
  shared-infrastructure / behavior-verification / scenario-machinery
  edges) — it does not prove landing-criteria executability.
