# Plan 26 — Legacy-registry importer stack removal (GD-1)

## Status

Proposed — not implemented.

## Traceability

GD-1 (legacy-registry importer stack removal), GD-3.

## Background & evidence

User clarification (binding, exact):

> "This project is not currently deployed. Disregard all legacy systems, and delete them where you can."

The legacy audit (live greps this session, at `postgres-django` @ `133a78f`)
classifies the entire registry-import stack as **verified obsolete**: the
service is not deployed, no imported projects exist, and the only consumers
of the stack are the stack itself, its tests, and documentation references.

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
untracked `sessions.txt`/`web/`; and all *current* features — path moves,
layout changes, redirects, and their state machines are **not legacy** (see
[19](19-path-move-preservation-and-ingress-validation.md)).

## Decision gates

None.

## Goal & bounded outcome

Delete the verified-obsolete legacy-registry importer stack in one bounded
removal task, after its verification gate passes, leaving the claim path
consistent with **whichever claim/credential model applies at execution
time** — before [04](04-claim-authorization-and-approved-paths.md):
fresh-claim only (the deployment bearer token plus a new project secret);
after 04: dashboard claims only (nested claims staff-only per D1's
exception), a publish to an unclaimed root fails
([D1](decisions/D1-approved-paths.md)), and **all publishing is held
fail-closed** until [05](05-project-modification-authorization.md)'s
cutover (04's interim publish hold — a publish to **any** root fails in
this interval — **the deployment window** of the
[README](README.md) rollout contract; existing content serves
unchanged); after
[05](05-project-modification-authorization.md)'s credential cutover: no
`project_secret` machinery exists at all (the adoption branch and
`secret_adopted` plumbing are already gone with it — the corresponding
inventory rows drop as **already removed**, recorded). This plan changes no
claim rules of its own in any ordering — zero dangling references, and a
green test suite.

## Scope

1. Remove the inventory items above (the two Python modules, the test file,
   the storage helpers/constants/import, the docstring/comment/doc-reference
   updates — the last are edits, the rest deletions). Inventory rows naming
   the *secret machinery itself* (`set_secret` call sites) are removed by
   [05](05-project-modification-authorization.md)'s cutover when it lands
   first; this plan removes whichever remain at execution time, recorded
   state-dependently.
2. `_resolve_project_for_publication` post-removal: the `else` branch
   (`:149–157`) disappears with its docstring mention, and the
   `secret_adopted` plumbing dies with it (inventory row above: return
   contract `:128,145,158`, caller `:351`, audit payload `:373` — simplified
   in the same change); a project row without a claimed secret can then only
   result from the (also-removed) import path, so finalize's defensive branch
   at `services.py:515–520` (unreachable through the API, per its own
   comment at `:516`) is re-reviewed in the same change and either kept as
   defense-in-depth or removed with justification — decision recorded at
   execution. (If 05's cutover landed first, both are already gone —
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

- Removing RTD configuration — [27](27-readthedocs-deconfiguration.md).
- Any change to claim authorization rules beyond deleting the adoption branch
  (claim *policy* is [04](04-claim-authorization-and-approved-paths.md)'s,
  aligned with [D1](decisions/D1-approved-paths.md) — DECIDED; the
  credential *cutover* is [05](05-project-modification-authorization.md)'s).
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

- Hard dependencies: none.
- Coordination (soft): [04](04-claim-authorization-and-approved-paths.md) and
  [05](05-project-modification-authorization.md) share the claim/services
  region — land in either order and rebase the other, keeping **the claim
  invariant that applies at each state's landing** (state-dependent: today an
  unclaimed-root claim requires the deployment bearer token plus a new
  project secret; once [04](04-claim-authorization-and-approved-paths.md)'s
  D1 dashboard-claim model lands, claims originate only in the dashboard and
  a publish to an unclaimed root fails; once
  [05](05-project-modification-authorization.md)'s cutover lands, no
  `project_secret` machinery exists at all). Ordering note:
  [05](05-project-modification-authorization.md) hard-depends on
  [04](04-claim-authorization-and-approved-paths.md) (the secret-machinery
  removal is only safe once CI never creates roots); the legacy
  secret-adoption branch (`services.py:149–157`) is removed by whichever of
  this plan and 05 lands first, the other rebases — after 04 it is already
  unreachable through the API (the publish path never claims).
  [D1](decisions/D1-approved-paths.md) (DECIDED — not implemented): the
  `_registry` reserved-segment disposition is **decided** there (retained as
  defense-in-depth, D1(d)) — this plan changes nothing about the reservation
  and blocks on nothing.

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

- **The removal must not weaken the claim path:** after the adoption branch is
  removed, an unclaimed-root claim still requires the deployment bearer token
  plus a new project secret (fresh-claim only — `_claim_root` at
  [`services.py:202–241`](../doc_hosting/registry/services.py) is untouched).
  Per [D1](decisions/D1-approved-paths.md)'s decided model, this fresh-claim
  requirement is itself superseded when
  [04](04-claim-authorization-and-approved-paths.md)'s dashboard-claim model
  lands (CI then never creates roots), and per
  [05](05-project-modification-authorization.md)'s cutover the secret
  machinery disappears entirely; the invariant at each state is preserved
  either way.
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

**Rollout execution: before-group or after-group — this plan's landing and
its full-suite check run only before the group or after
[05](05-project-modification-authorization.md)'s cutover, never inside the
deployment window** (no full-suite run is possible there — see
[04](04-claim-authorization-and-approved-paths.md)'s window test scope and
the [README](README.md) rollout contract). Its verification is grep/suite
based and never publishes. The three states below are **descriptive** of
what the claim/credential guard does in each state — the middle (window)
state describes the hold's behavior; it is **not** a claim that this plan
lands there or that the full suite runs there.

- The verification gate's greps (before and after).
- Full suite green after removal, including `tests/unit/test_storage.py`
  minus the two legacy assertions and the claim/upload tests — **asserting
  whichever claim/credential model applies at execution time**
  (state-dependent, same as the Goal/Acceptance): **before**
  [04](04-claim-authorization-and-approved-paths.md): fresh-claim behavior
  (bearer + new project secret; a claimed project with an unset secret no
  longer exists as a reachable state); **after** 04 (pre-05 — **descriptive
  of the guard's window behavior; not a landing or full-suite state for
  this plan**): dashboard-only
  claims (nested claims staff-only per D1's exception), a publish to an
  unclaimed root fails, no legacy-secret adoption path exists, **and every
  begin/finalize is held fail-closed** (04's interim publish hold — a
  publish to any root is intentionally disabled, never valid, in this
  interval); **after**
  [05](05-project-modification-authorization.md)'s
  cutover: no `project_secret` machinery exists anywhere in the claim path.
  Finalize's defensive branch decision from Scope item 2 is asserted either
  way.
- `uv run pytest` (and CI) green — **run before the group or after 05's
  cutover, never inside the deployment window**.

## Acceptance criteria

- [ ] The pre-removal checks passed before removal, with the grep output
      attached.
- [ ] Every inventory item above is removed/updated — including
      `README.md:21`'s "pre-migration" framing, the
      `manage-control-plane.rst:81` "import" category, and the
      `secret_adopted` plumbing (`services.py:128,145,158,351,373`); the
      `storage-layout.rst` `:100` cross-reference survives (page still links
      `http-api` and `management`). Items already removed by
      [05](05-project-modification-authorization.md)'s cutover (if it landed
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
- [ ] The claim-path invariant matches the execution order — **before**
      [04](04-claim-authorization-and-approved-paths.md): an unclaimed-root
      claim still requires the deployment bearer token and sets a new project
      secret; **after** 04 (pre-05): a publish to an unclaimed root fails,
      claims exist only via the dashboard (nested claims staff-only per D1's
      exception) ([D1](decisions/D1-approved-paths.md)), and **all
      publishing is intentionally disabled** by 04's interim hold (no publish
      is valid in this interval); **after**
      [05](05-project-modification-authorization.md)'s cutover: no
      `project_secret` machinery exists — and in **every** ordering no
      secret-adoption path remains and this plan changes no claim rules of
      its own. (Mirrored in 04's acceptance.)
- [ ] `Any` remains imported and used in `storage.py`; `json` and the
      registry constants are gone.
- [ ] `uv run pytest` green after removal — **run before the group or after
      [05](05-project-modification-authorization.md)'s cutover, never
      inside the deployment window** (no full-suite pass is claimed in the
      window; its guard behavior there is descriptive only).

## Validation evidence to attach on execution

Pre- and post-removal grep outputs (scope including `DESIGN.md`,
`README.md`, and `docs/how-to/`); test-suite run; the finalize-branch
decision note; the D1 `_registry`-disposition cross-reference (decided:
retained, D1(d)); the doc-diffs showing the preserved `:100`
cross-reference, the `DESIGN.md:187` reserved-segment reservation, and the
`:324–326` checksum-verification framing.
