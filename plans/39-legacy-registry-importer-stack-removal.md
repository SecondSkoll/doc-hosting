# Plan 39 — Legacy-registry importer stack removal

## Status

Proposed — not implemented.

**Plan type:** Engineering (removal). **Lineage:** formerly plan 26
(renumbered and amended in the updated-requirements replan; the
claim-invariant states collapse to two — pre-08 and post-08 — with the old
group/window references re-pointed to
[06](06-project-registration-and-approval-flow.md)/[08](08-minimal-publish-credential-cutover.md)).

## Traceability

**Requirements (updated):** no updated-requirement row (directive-only work
— GD-1 from the binding user clarification; labeled as such per the set's
artifact-inventory convention).

**Legacy IDs:** GD-1 (legacy-registry importer stack removal), GD-3 —
historical cross-reference only (the old assessment basis is a deleted
working-tree file; state at git `133a78f`).

## Background & evidence

User clarification (binding, exact):

> "This project is not currently deployed. Disregard all legacy systems, and delete them where you can."

The legacy audit (live greps at `postgres-django` @ `133a78f`) classifies the
entire registry-import stack as **verified obsolete**: the service is not
deployed, no imported projects exist, and the only consumers of the stack
are the stack itself, its tests, and documentation references.

**Scope inventory (verified):**

| Item | Evidence |
|---|---|
| `doc_hosting/registry/importer.py` | Self-described "Idempotent importer for legacy S3 `_registry` metadata" (`:1`); sole caller is the management command |
| `doc_hosting/registry/management/commands/import_legacy_registry.py` | Wraps `importer.import_legacy_registry` (`:32`) |
| `tests/unit/test_importer.py` | Importer test suite |
| `doc_hosting/storage.py` legacy helpers | `list_registry_root_paths` (`:168–178`), `get_registry` (`:180–185`) — used **only** by `importer.py:65,71` and `tests/unit/test_storage.py:83–85` |
| `doc_hosting/storage.py` constants | `REGISTRY_PREFIX`/`REGISTRY_SUFFIX` (`:20–21`, used only at `:171,176,177,182`) — dead once the helpers go |
| `doc_hosting/storage.py` imports | `json` (`:11`, used only at `:185`) — dead once `get_registry` goes. **`Any` (`:12`) is retained** — still used at `:72,:89,:100,:112`; the check is "imports left unused," not blanket removal |
| `doc_hosting/storage.py` module docstring | Legacy sentences (`:1–7`, legacy text at `:4–6`) — updated to describe current storage only |
| Legacy secret-adoption branch in `_resolve_project_for_publication` | `services.py:149–157` (else-branch: comment `:150–153`, `set_secret` `:154`, save `:155`, flags `:156–157`), docstring mention `:129–130`; exists solely to adopt secrets for imported projects |
| `admin.py:76` comment | "…(or adopted by the legacy importer), never hand-made" |
| `registry/__init__.py:1` docstring | "…control-plane models, services, admin and importer." |
| `docs/reference/storage-layout.rst:63–100` | The entire "Legacy registry import" section: header `:63–64` through the JSON example ending `:98`; the trailing cross-reference at `:100` (linking `http-api` and `management`) is **non-legacy and preserved** — re-attached to the end of the preceding section when the legacy section is removed |
| `docs/reference/http-api.rst:100–101` | "If legacy import created an unclaimed project, its first fully authenticated upload adopts the supplied secret." |
| `DESIGN.md:184–186` | The `_registry/` legacy-JSON framing: "The reserved `_registry/` prefix holds **legacy registry JSON** … a read-only import input: the importer reads it and never writes it". **The reserved-segment reservation at `:187` (`api`, `manage`, `health`, `_registry`) is *current* enforced behavior (`doc_hosting/paths.py:17`, used at `services.py:805,1508,1757`) and is left unchanged by this plan — its disposition is *decided*: [D1](decisions/D1-approved-paths.md)(d) resolved — `_registry` is **retained** in `RESERVED_SEGMENTS` as harmless defense-in-depth after this plan lands**: the edit removes the legacy framing, never the reservation text (mirroring the `storage-layout.rst:100` cross-reference care) |
| `DESIGN.md:264–266` | "The legacy importer is the deliberate exception; it can reconstruct publication metadata from existing ``_registry`` records without re-verifying the referenced objects." |
| `DESIGN.md:292–297` | The entire `### Legacy import` section: header `:292`, body `:294–297` (`manage.py import_legacy_registry` at `:294`, ending "…the first fully authenticated upload adopts one.") |
| `DESIGN.md:324–327` | The Security-facts bullet's legacy sentence at `:326–327` ("Legacy imports remain a separate migration path and do not provide that guarantee."); the bullet's current-behavior framing at `:324–326` (register-only endpoint removed; publications checksum-verified at finalize) is preserved |
| `README.md:21` (repository root) | "S3 contains only published files and any pre-migration `_registry/` JSON." — the "pre-migration `_registry/` JSON" framing is removed with the importer (verified text at `README.md:21`) |
| `docs/how-to/manage-control-plane.rst:81` | The audit-event category list includes "import" ("redirect changes, import, and operation request/switch/completion") — the importer's `registry.imported` event (`importer.py:130`); the category entry is removed with the importer |
| `secret_adopted` plumbing | Dead once the adoption branch is removed: the 3-tuple return and docstring (`services.py:128`), initialization (`:145`), return (`:158`), the caller unpacking in `begin_upload` (`:351`), and the `"secret_adopted"` key in every `project.claimed` audit payload (`:373`) — simplified in the same change (return contract and audit payload drop the flag) |
| finalize defensive comment `services.py:516` | "Unreachable through the API (begin claims or adopts the secret); kept so finalize can never authenticate against an unclaimed project." — updated together with the Scope-item-2 branch decision (the "or adopts" wording dies with the adoption path) |

**Explicitly out of scope:** vendored charm libraries
(`charm/lib/charms/*/v0/smtp.py`, `data_interfaces.py` — third-party code);
the working tree's `sessions.txt` (tracked at HEAD; externally deleted
  in the working tree — the deletion preserved per the scope contract)
  and untracked `web/`; and all *current* features — path moves,
layout changes, redirects, and their state machines are **not legacy** (see
[30](30-path-move-preservation-charter-and-multi-domain-ingress-runbook.md)).

## Decision gates

None.

## Goal & bounded outcome

Delete the verified-obsolete legacy-registry importer stack in one bounded
removal task, after its verification gate passes, leaving the claim path
consistent with **whichever claim/credential model applies at execution
time** — the two states are:

- **Pre-[08](08-minimal-publish-credential-cutover.md):** the legacy claim
  route (claim-by-first-publish under the legacy credential pair) is the
  current verified behavior; [06](06-project-registration-and-approval-flow.md)'s
  approval machinery exists but is **inert** (no enforcement).
- **Post-08:** no `project_secret` machinery exists at all (the adoption
  branch and `secret_adopted` plumbing are already gone with the cutover —
  the corresponding inventory rows drop as **already removed**, recorded);
  CI never creates roots; a publish to an unclaimed/unapproved root fails.

This plan changes no claim rules of its own in either ordering — zero
dangling references, and a green test suite.

## Scope

1. Remove the inventory items above (the two Python modules, the test file,
   the storage helpers/constants/import, the docstring/comment/doc-reference
   updates — the last are edits, the rest deletions). Inventory rows naming
   the *secret machinery itself* (`set_secret` call sites) are removed by
   [08](08-minimal-publish-credential-cutover.md)'s cutover when it lands
   first; this plan removes whichever remain at execution time, recorded
   state-dependently.
2. `_resolve_project_for_publication` post-removal: the `else` branch
   (`:149–157`) disappears with its docstring mention, and the
   `secret_adopted` plumbing dies with it (inventory row above: return
   contract `:128,145,158`, caller `:351`, audit payload `:373` — simplified
   in the same change); a project row without a claimed secret can then only
   result from the (also-removed) import path **or from
   [06](06-project-registration-and-approval-flow.md)'s approval flow —
   whose rows are created unadoptable and rejected by the legacy
   authentication paths (plan 06's guard; the guard's check remains in
   place until [08](08-minimal-publish-credential-cutover.md)'s cutover
   removes those paths wholesale, so removing the adoption branch here never
   opens the approved rows to adoption or claim)**, so finalize's defensive
   branch at `services.py:515–520` (unreachable through the API for
   legacy-path rows, per its own comment at `:516`) is re-reviewed in the
   same change and either kept as defense-in-depth or removed with
   justification — decision recorded at execution, accounting for both
   secret-less row classes (import-path rows before their removal;
   06-created unadoptable rows while the guard is live). (If 08's cutover landed first, both are already gone —
   recorded, not re-removed.)
3. Documentation edits preserve the non-legacy content around what they
   remove (mirroring the reviewer watchpoint on `storage-layout.rst`): the
   trailing cross-reference at `:100` is re-attached so
   `http-api`/`management` links from the storage-layout page survive, and
   `DESIGN.md`'s reserved-segment reservation at `:187` stays in place
   untouched — **the reservation's fate is decided**:
   [D1](decisions/D1-approved-paths.md)(d) retains `_registry` in
   `RESERVED_SEGMENTS` as harmless defense-in-depth after this plan lands,
   and this plan changes nothing about it. The `DESIGN.md` edits remove the
   legacy framing (`:184–186`, `:264–266`, `:292–297`, `:326–327`) and the
   legacy-only premise of the `:324–327` bullet, never the reservation text
   or the checksum-verification framing.
4. Nothing else: no workflow, charm, or configuration references the command
   (verified — see the gate below).

## Non-goals

- Removing RTD configuration — [40](40-readthedocs-deconfiguration.md).
- Any change to claim authorization rules beyond deleting the adoption branch
  (claim *policy* is [06](06-project-registration-and-approval-flow.md)'s
  machinery + [08](08-minimal-publish-credential-cutover.md)'s enforcement,
  aligned with [D1](decisions/D1-approved-paths.md) as amended — DECIDED; the
  credential *cutover* is 08's).
- Touching vendored charm libraries or untracked files.
- Any data operations: nothing was ever imported (there is no `_registry/`
  content in any real bucket), so no bucket or database cleanup exists.

## Proposed approach

Single removal change executed in this order: (1) run the pre-removal checks;
(2) delete code and tests; (3) apply the documentation/comment edits
(preserving the `:100` cross-reference); (4) run the post-removal checks and
full test suite; (5) attach evidence.

**Verification gate (pre-removal checks and post-removal completion):**

- Before removal: recheck the scope inventory and confirm that references to
  the symbols and passages below are confined to the removal inventory or
  retained historical evidence; investigate any additional active consumer
  before proceeding. Existing inventory references are expected at this stage.
- After removal: a fresh grep proving zero remaining active references to `import_legacy_registry`,
  `importer` (in `registry/` context), `list_registry_root_paths`,
  `get_registry`, `REGISTRY_PREFIX`, `REGISTRY_SUFFIX`, `secret_adopted`,
  `adopt` (claim-context), `pre-migration`, `registry.imported`, and the
  legacy doc passages — **including `DESIGN.md`'s four legacy passages**
  (`:184–186`, `:264–266`, `:292–297`, `:326–327`), the repository root
  `README.md:21` "pre-migration" framing, and the
  `docs/how-to/manage-control-plane.rst:81` "import" category — all in the
  grep scope. Retained assessment reports and `plans/` are historical/planning
  evidence, not active consumers, and are excluded from the zero-reference
  result; record these exclusions with the output.
- Before removal: confirmed helper usage limited to the importer and the two storage-test
  assertions (`importer.py:65,71`; `tests/unit/test_storage.py:83–85`) —
  re-verified immediately before removal, not assumed from this plan.
- Before removal: no invocation outside the inventoried command/importer and
  tests (grep over
  `.github/`, `charm/`, `doc_hosting/`, `DESIGN.md`, `README.md`,
  `docs/how-to/`).
- `uv run pytest` green **after** removal.

## Dependencies & coordination

- **Prerequisites (hard dependencies):** none.
- Ordering note: this plan has no prerequisites (placed by theme where soft
  coordinations are satisfiable); its verification is grep/suite based and
  never publishes. Its claim-invariant states reference
  [06](06-project-registration-and-approval-flow.md)'s inert machinery and
  [08](08-minimal-publish-credential-cutover.md)'s cutover exactly as above
  — state-dependent, recorded at execution. No coupled-landing mechanism of any kind exists (the [README](README.md) ordering
  contract).
- Coordination (soft): [06](06-project-registration-and-approval-flow.md)
  and [08](08-minimal-publish-credential-cutover.md) share the
  claim/services region — land in either order and rebase the other,
  keeping **the claim invariant that applies at each state's landing**
  (pre-08: the legacy claim route is the current verified behavior; post-08:
  no `project_secret` machinery exists at all). Ordering note: 08's
  cutover removes the secret machinery outright; the legacy secret-adoption
  branch (`services.py:149–157`) is removed by whichever of this plan and
  08 lands first, the other rebases.
  [D1](decisions/D1-approved-paths.md) (DECIDED — not implemented, amended):
  the `_registry` reserved-segment disposition is **decided** there
  (retained as defense-in-depth, D1(d)) — this plan changes nothing about
  the reservation and blocks on nothing.

## Affected components

`doc_hosting/registry/importer.py` (delete),
`doc_hosting/registry/management/commands/import_legacy_registry.py` (delete),
`tests/unit/test_importer.py` (delete), `doc_hosting/storage.py` (helpers,
constants, `json` import, docstring), `doc_hosting/registry/services.py`
(adoption branch + docstring + `secret_adopted` plumbing at
`:128,145,158,351,373` + finalize comment `:516`), `doc_hosting/registry/admin.py`
(`:76` comment), `doc_hosting/registry/__init__.py` (`:1` docstring),
`docs/reference/storage-layout.rst` (`:63–100`, preserving `:100`),
`docs/reference/http-api.rst` (`:100–101`), `DESIGN.md` (`:184–186` legacy
framing, `:264–266`, `:292–297`, `:326–327` — preserving the `:187`
reserved-segment reservation and the `:324–326` current-behavior framing),
`README.md` (`:21` "pre-migration" framing), `docs/how-to/manage-control-plane.rst`
(`:81` "import" event category), `tests/unit/test_storage.py` (`:83–85`
assertions).

## Data model change & development-reset expectation

No schema fields change; the removal deletes a code path, not data. No
imported data exists in any environment (nothing was ever imported), so no
data implications of any kind.

> **Development data reset expectation:** the service is not deployed. Landing this change may require resetting or discarding local development databases and MinIO buckets. That reset is an explicit, manual developer action documented here — never an automatic deletion — and there is no production data to preserve. No historical migration or backfill is part of this plan.

## Security considerations

- **The removal must not weaken the claim path:** the claim-invariant states
  are exactly the two recorded in the Goal — **pre-08:** the legacy claim
  route (bearer + new project secret at the first publish) is the current
  verified behavior, untouched by this plan; **post-08:** no `project_secret`
  machinery exists anywhere in the claim path (08's cutover removed it, and
  this plan's adoption-branch removal is subsumed there). The invariant at
  each state is preserved either way.
- The storage-legacy removal deletes read-only bucket helpers; no serving,
  presigning, or verification path changes.
- The removed adoption branch handles the supplied project secret; removal
  evidence and audit payloads must never include secret values.

## Rollback

Revert the removal commit. No data implications: nothing imported ever
existed, and the removed path only ever *read* legacy registry objects.
Standing rule 1 is not engaged: this plan installs no guard (it removes a
dead read-only path); the guard-owning plans' own rollback rules govern
their guards.

## Testing plan

**Ordering note:** this plan's landing and its full-suite check run at any
permissible point in the sequence — its verification is grep/suite based and
never publishes. The two claim-invariant states are **descriptive** of what
the claim/credential machinery does in each state; the recorded run states
which applied. No coupled-landing mechanism of any kind exists
(the [README](README.md) ordering contract).

- The verification gate's greps (before and after).
- Full suite green after removal, including `tests/unit/test_storage.py`
  minus the two legacy assertions and the claim/upload tests — **asserting
  whichever claim/credential model applies at execution time**
  (state-dependent, same as the Goal/Acceptance): **pre-08**, the legacy
  claim route is current verified behavior (a claimed project with an
  unset secret no longer exists as a reachable state for **legacy-path
  rows** once the adoption branch is removed; 06-created unadoptable rows
  remain rejected by the guard until 08's cutover — recorded); **post-08**, no `project_secret` machinery exists
  anywhere in the claim path. Finalize's defensive branch decision from
  Scope item 2 is asserted either way.
- `uv run pytest` (and CI) green.

## Acceptance criteria

- [ ] The pre-removal checks passed before removal, with the grep output
      attached.
- [ ] Every inventory item above is removed/updated — including
      `README.md:21`'s "pre-migration" framing, the
      `manage-control-plane.rst:81` "import" category, and the
      `secret_adopted` plumbing (`services.py:128,145,158,351,373`); the
      `storage-layout.rst` `:100` cross-reference survives (page still links
      `http-api` and `management`). Items already removed by
      [08](08-minimal-publish-credential-cutover.md)'s cutover (if it landed
      first) are recorded as such, not re-removed.
- [ ] `DESIGN.md`'s four legacy passages (`:184–186`, `:264–266`,
      `:292–297`, `:326–327`) are removed, while the `:187` reserved-segment
      reservation and the `:324–326` checksum-verification framing remain
      intact.
- [ ] `RESERVED_SEGMENTS` is **unchanged** by this removal; the `_registry`
      disposition is decided in [D1](decisions/D1-approved-paths.md)(d) —
      retained as defense-in-depth — and this plan neither changes nor
      re-opens it.
- [ ] After removal, a zero-reference grep over active code and documentation
      (case-aware, `registry`-context, scope including `README.md`, `DESIGN.md`,
      and `docs/how-to/`, excluding retained assessment reports and `plans/`
      as specified above) finds no importer/legacy-helper/adoption references.
- [ ] The claim-path invariant matches the execution state — **pre-08**: the
      legacy claim route still works exactly as the current verified
      behavior; **post-08**: no `project_secret` machinery exists — and in
      **every** ordering no secret-adoption path remains and this plan
      changes no claim rules of its own. (Mirrored in 08's acceptance.)
- [ ] `Any` remains imported and used in `storage.py`; `json` and the
      registry constants are gone.
- [ ] `uv run pytest` green after removal.

## Validation evidence to attach on execution

Pre- and post-removal grep outputs (scope including `DESIGN.md`,
`README.md`, and `docs/how-to/`); test-suite run; the finalize-branch
decision note; the D1 `_registry`-disposition cross-reference (decided:
retained, D1(d)); the doc-diffs showing the preserved `:100`
cross-reference, the `DESIGN.md:187` reserved-segment reservation, and the
`:324–326` checksum-verification framing.
