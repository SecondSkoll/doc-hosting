# D4 — Default language selection

## Status

DECIDED — not implemented.

## Context & evidence

Assessment risk RK-4: "Default-version URLs need an explicit language
decision. The current default layout includes both language and version; the
requirement's root-to-default example does not say how to choose a language."
Under the language+version layout, a request for the bare project root (for
example `/docs`) currently returns 404 instead of selecting a language and
version ([`tests/unit/test_serving.py:56–60`](../../tests/unit/test_serving.py);
`parse_serving_url`,
[`services.py:1974–2007`](../../doc_hosting/registry/services.py), returns
`None` when the URL lacks the enabled dimension segments).

Current defaults that exist in code (evidence, not choices):
`DEFAULT_LANGUAGE_LABEL = "en"` in
[`services.py:65`](../../doc_hosting/registry/services.py) is the label used
when the language dimension is *disabled*, and the publisher's CLI default is
`--language en` ([`scripts/publish.py:212`](../../scripts/publish.py)). Neither
is a root-redirect default-language policy; this record decides that policy.
The *version* half of the default-version redirect is plan
[`06`](../06-default-version-and-root-redirect.md)'s design.

## Owner

Michael P

## Options

Historical assessment-derived options — the selection is recorded by the
markers below and the Resolution.

1. **Per-project configured default language** — an operator/maintainer sets
   the project's default language through an audited control; the root
   redirects to that language. **Superseded by the resolution.**
2. **Infer the sole language** — when a project publishes exactly one language,
   the root redirects to it; projects with multiple languages require option 1
   or serve an explicit choice page. **Superseded by the resolution.**
3. **Deployment-wide constant** — one default language for all projects.
   **Chosen.**

## Required output

A written statement of: (a) which option (or stated alternative) applies; (b)
the fallback behavior when the rule cannot resolve a language (for example, a
project with zero or multiple languages and no configured default); (c) that
the chosen rule is what plan 06's root→default redirect implements.

## Blocks

Original decision dependencies; plan alignment was applied in the
plans-alignment update (see each plan's *Decision gates*).

- [`06`](../06-default-version-and-root-redirect.md) — default version and
  root redirect (original decision dependency; alignment applied).

## Resolution

Approved product decisions; the approved behavior is future policy, not a
description of current implementation.

**(a) Chosen option.** Deployment-wide default language: **English**
(record option 3). The **default URL layout is `/<root>/<version>/`** — the
language segment is **absent unless a project specifically configures the
language dimension**; when configured, English appears as `/en/`.

**(b) Fallback.** If the resolved version has no `en` publication but
**exactly one** language is available, redirect to that sole language;
otherwise **404**. **Segment order: language before version**
(`/docs/en/1.5.0/page`) — the current code order, retained.

**(c) Plan 06 confirmation.** Confirmed: plan
[`06`](../06-default-version-and-root-redirect.md)'s root→default redirect
implements exactly this rule — the language half per this record, the
version half per [D3](D3-latest-stable-definition.md)'s `default` marker.

### Followups (out of scope for this record's update)

- Plan [`06`](../06-default-version-and-root-redirect.md) alignment —
  **completed in the plans-alignment update.** This record does not declare
  any plan unblocked.
- Stale `OPEN`/`blocked-until-resolved` references in
  [`README.md`](../README.md) and
  [`000-traceability-index.md`](../000-traceability-index.md) — **corrected in
  the plans-alignment update.**
- Deferred details: none material; layout-flags machinery unchanged (plan
  [`08`](../08-versioning-schema-and-ordering.md)'s orthogonality note
  stands).
