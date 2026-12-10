# Investigation Report: Project Requirements Coverage

## Executive Summary

**No—all requirements in `project-reqs.md` have not been addressed.** The project has a functioning static-documentation upload and serving path, version-labelled publications, staff-operated redirects and path moves, and a manual publishing workflow. The largest remaining gaps are **default-version behavior, reader-facing version switching, contributor-scoped authorization, automatic publishing, and branch/tag automation**. Publishing also writes to live object keys before finalization, so a failed replacement can affect what readers see.

> 🧠 **From Hindsight memory (Component map)** — The project separates a Django/PostgreSQL control plane from FastAPI/S3 serving. I used that map to locate the relevant components, then checked the claims against the current code and tests.

## Scope and Environment

- **Question:** Whether the Core and High value requirements in [`project-reqs.md`](project-reqs.md) are met.
- **Baseline:** Git commit `133a78f`, Linux x86-64, Python 3.12.3. The requirements file is untracked; the existing untracked `sessions.txt` and `web/` were left untouched.
- **Validation:** Source, workflow, documentation, and test inspection; local unit tests using the repository’s SQLite fallback and mocked S3. No external deployment or GitHub Actions run was tested.
- **Assumption:** A requirement counts as complete only when the requested behavior is available in this project—not merely possible through a custom downstream workflow or documentation theme.

## Method

I mapped each requirement to the serving route, registry models and services, publisher, workflow, guides, and tests. I ran:

```text
python -m pytest tests/unit -q
268 passed, 1 skipped in 234.86s
```

The skipped test exercises PostgreSQL-specific claim concurrency. This run used a temporary Python 3.12 environment; it did not validate the deployed stack.

## Findings

### 1. Core serving and version behavior

| Requirement | Assessment | Evidence and remaining work |
|---|---|---|
| Serve HTML on approved paths | **Partial** | The server requires a registered root and valid URL layout, then fetches HTML from S3; unknown roots return 404 ([`server.py:310–337`](doc_hosting/server.py#L310-L337), [`test_serving.py:13–65`](tests/unit/test_serving.py#L13-L65)). **Caveat:** it does not check that the requested version or object belongs to a completed, enabled publication. A matching object under a claimed root can be served directly. |
| Serve PDF when PDF generation is enabled | **Partial** | The publisher includes arbitrary build files, and serving infers `.pdf`’s media type ([`publish.py:89–101`](scripts/publish.py#L89-L101), [`server.py:154–165`](doc_hosting/server.py#L154-L165)). A PDF build target exists, but the supplied publish workflow builds only `dirhtml`; there is no PDF-enable setting or workflow that publishes a PDF alongside HTML ([`docs/Makefile:163–179`](docs/Makefile#L163-L179), [`publish-docs.yaml:33–56`](.github/workflows/publish-docs.yaml#L33-L56)). |
| Switch between alternate versions | **Partial** | Separate version URLs and a versions-discovery API exist ([`server.py:284–302`](doc_hosting/server.py#L284-L302)). The host does not provide a reader-facing version switcher or add one to served HTML; the checked header template has no version control ([`docs/_templates/header.html`](docs/_templates/header.html)). |
| Designate a default version and redirect the project root to it | **Missing** | `Project` has no default-version field ([`models.py:34–49`](doc_hosting/registry/models.py#L34-L49)). Under the normal language-and-version layout, `/docs` returns 404 rather than selecting a version ([`test_serving.py:56–60`](tests/unit/test_serving.py#L56-L60)). The publisher’s `latest` label is not a default-version redirect. |
| Set a versioning schema | **Missing** | Versions are accepted and stored as URL-safe labels; the layout flags control whether a version appears in the URL, not a configurable schema, ordering, or selection rule ([`models.py:34–49,75–92`](doc_hosting/registry/models.py#L34-L92), [`publish.py:64–68`](scripts/publish.py#L64-L68)). |
| Show a non-default-version banner, with an off switch | **Missing** | There is neither a default/latest-stable designation nor a banner setting. Serving returns stored HTML bytes without inserting a banner ([`server.py:154–165,310–337`](doc_hosting/server.py#L154-L165)). |

**Confidence:** High for the code-level assessments and locally tested serving behavior; medium for what an independently customized documentation build might display, since this audit covers the supplied project.

### 2. Setup and project control

| Requirement | Assessment | Evidence and remaining work |
|---|---|---|
| Easy, secure setup; only authorized teams/projects can create or modify projects | **Partial** | Publishing requires a global bearer token and a project secret. But the first holder of the global token can claim an unclaimed root with their chosen secret; there is no team/repository approval rule ([`server.py:210–245`](doc_hosting/server.py#L210-L245), [`services.py:202–241`](doc_hosting/registry/services.py#L202-L241)). |
| Enable or disable served versions | **Missing** | `Publication` has no enabled flag ([`models.py:75–92`](doc_hosting/registry/models.py#L75-L92)). Deleting its metadata row is not a reversible disable mechanism—and serving does not require that row ([`admin.py:142–195`](doc_hosting/registry/admin.py#L142-L195), [`server.py:323–337`](doc_hosting/server.py#L323-L337)). |
| Map branches or tags to served versions | **Partial** | The publisher defaults to a tag name on tag pushes, or `latest` otherwise, and accepts `--version`; no configurable branch/tag mapping is stored or applied ([`publish.py:64–68,213–217`](scripts/publish.py#L64-L68)). |
| Move projects to another path | **Implemented within the service** | A staff-operated migration copies objects, switches the root, and installs an old-path redirect. A unit test moves `docs` to `project-2/docs` ([`test_root_migration.py:65–105`](tests/unit/test_root_migration.py#L65-L105)). Routing an example such as `ubuntu.com/<project>/docs/` to this service still depends on external ingress configuration, which was not tested. |
| Add redirects above one version | **Partial** | Staff can create exact or prefix redirects, and a root move creates a root-level redirect ([`services.py:857–892`](doc_hosting/registry/services.py#L857-L892)). Ordinary redirect creation rejects a source that shadows a registered project root, so this does not supply an arbitrary root-to-default-version rule ([`services.py:793–835`](doc_hosting/registry/services.py#L793-L835)). |
| Limit control to relevant contributors; add teams and individuals as maintainers | **Missing** | Projects hold a shared secret, not maintainer/team memberships ([`models.py:34–73`](doc_hosting/registry/models.py#L34-L73)). The inspected admin controls do not enforce project-specific contributor permissions ([`admin.py:71–140`](doc_hosting/registry/admin.py#L71-L140)). Staff access and possession of a shared secret are not individual or team authorization. |

**Confidence:** High for model, service, and test findings; the external routing limit is an explicit scope boundary.

### 3. Publishing, onboarding, and high-value automation

| Requirement | Assessment | Evidence and remaining work |
|---|---|---|
| Successful merge to a configured branch or tag automatically updates docs | **Partial** | The docs workflow builds before publishing, but has **only** a manual `workflow_dispatch` trigger ([`publish-docs.yaml:3–14,33–56`](.github/workflows/publish-docs.yaml#L3-L56)). The `main`-push test workflow is not a docs-publish trigger ([`test.yaml:3–7`](.github/workflows/test.yaml#L3-L7)). |
| Detailed transition steps: Actions, secrets, RTD environment variables | **Partial** | The publishing guide lists the new variables/secrets and manual procedure ([`publish-documentation.rst:4–56`](docs/how-to/publish-documentation.rst#L4-L56)). It does not provide an existing-project migration walkthrough or map existing Read the Docs environment variables to replacements. RTD remains configured for this repository ([`.readthedocs.yaml`](.readthedocs.yaml)). |
| Rapid serving of new builds | **Unverified; consistency risk** | Uploads go to URL-shaped keys that serving reads directly; there is no measured publish-to-visible latency or cache-freshness target ([`services.py:303–312,389–406`](doc_hosting/registry/services.py#L303-L406), [`server.py:323–337`](doc_hosting/server.py#L323-L337)). An earlier **local** experiment recorded a replacement page becoming visible before finalization and staying visible after finalization failed ([`HA_PRODUCTION_ASSESSMENT.md:33–38`](HA_PRODUCTION_ASSESSMENT.md#L33-L38)); the current key and read paths remain consistent with that risk. |
| Multiple projects in one repository | **Partial** | Separate roots and publisher `--root-path`/`--build-dir` options permit multiple invocations ([`models.py:34–49`](doc_hosting/registry/models.py#L34-L49), [`publish.py:201–212`](scripts/publish.py#L201-L212)). The supplied workflow builds one fixed source and publishes once ([`publish-docs.yaml:36–56`](.github/workflows/publish-docs.yaml#L36-L56)). |
| Custom build commands | **Partial** | The publisher can ingest output from any pre-run builder via `--build-dir`, but the supplied workflow hard-codes its Sphinx command and exposes no custom-build setting ([`publish.py:201–206`](scripts/publish.py#L201-L206), [`publish-docs.yaml:36–37`](.github/workflows/publish-docs.yaml#L36-L37)). |
| Regex-select new branches or tags | **Missing** | No discovery or configurable regex selection appears in the supplied docs workflow, publisher version selection, or publication metadata ([`publish-docs.yaml:3–14`](.github/workflows/publish-docs.yaml#L3-L14), [`publish.py:64–68`](scripts/publish.py#L64-L68)). |
| Automatically disable a superseded branch/tag when a higher version deploys | **Missing** | There is no version enablement state, branch/tag identity, or version-precedence rule to drive this action ([`models.py:75–92`](doc_hosting/registry/models.py#L75-L92), [`services.py:577–595`](doc_hosting/registry/services.py#L577-L595)). |

**Confidence:** High for the checked-in workflow and code; performance and deployed freshness remain unmeasured.

## Risks and Edge Cases

1. **Publication metadata is not a serving gate.** A future “disable version” control would be ineffective unless the serving path also enforces it.
2. **Finalize is not a live-content switch.** It atomically updates database metadata after verification, but files are uploaded to the live prefix first. Interrupted replacement builds can expose mixed content.
3. **Project-level authorization needs a separate design.** A shared project secret protects an existing claim but cannot identify which team or individual made a change.
4. **Default-version URLs need an explicit language decision.** The current default layout includes both language and version; the requirement’s root-to-default example does not say how to choose a language.

## Conclusion and Recommendations

The project is a credible **manual publishing and serving foundation**, not a complete implementation of the requirements. A practical order for the remaining work is:

1. Define project ownership and per-project maintainer permissions, including who may claim a root.
2. Make serving depend on completed, enabled publications; add reversible per-version enablement.
3. Add default-version and stable-version policy, root redirects, a version switcher, and the configurable banner.
4. Make publication of replacement builds an atomic content switch before relying on rapid visibility or adding a cache.
5. Add configurable branch/tag mappings and successful-build publish triggers; then add regex discovery and superseded-version policy.
6. Extend the supplied workflow and transition guide for custom builders, multiple projects, PDFs, and migration from RTD.

## Limitations and Open Questions

The unit suite passed, but the PostgreSQL-specific test was skipped. I did not run Juju integration tests, GitHub Actions, a PDF publish, an external ingress/CDN, or a latency benchmark. Product decisions are still needed for “approved paths,” the versioning schema and precedence rules, “latest stable,” default language, and what “rapid” means in measurable terms.

## Local Changes

The investigation did not intentionally edit project files. A temporary Python environment under `/tmp/opencode/doc-hosting-audit-venv` was created to run tests and removed afterward. An initial editable install failed because setuptools detected multiple top-level packages (`web`, `charm`, and `doc_hosting`); installing the declared runtime/test dependencies into that temporary environment allowed the tests to run. The pre-existing untracked files were left untouched.

This Markdown report was subsequently saved as `REQUIREMENTS_ASSESSMENT.md` at the user's request.
