# Charm development best practices: investigation report

**Investigation date:** 2026-09-17

This explanation reviews development, testing, continuous integration (CI),
and lifecycle practices for the charm in this repository. It compares the
repository state with current Canonical guidance to support prioritisation; it
does not prescribe an implementation or assess the application as a whole.
For procedures and exact project interfaces, use the existing
[how-to guides](docs/how-to/index.rst) and
[reference documentation](docs/reference/index.rst).

## Evidence convention

- **Observed** — read directly from a repository file at the cited lines.
- **Supported** — stated by an authoritative upstream source checked on the
  investigation date.
- **Inferred** — a reasoned assessment from observed and supported evidence,
  but not directly verified.
- **Unverified** — evidence was unavailable or the relevant operation was not
  performed; no conclusion should be drawn without further investigation.

## Executive assessment

**Observed:** The repository has a compact 12-factor FastAPI charm, a
reproducible lock for the workload, application unit and deployed integration
tests, artifact-building CI, and automatic publication to `latest/edge`.
However, the charm-local test paths configured in `charm/tox.ini` do not exist,
and CI runs neither charm lint/static checks nor a Juju integration suite.

**Inferred:** These characteristics are coherent with a proof of concept, as
the repository describes itself, but they are not sufficient evidence of a
mature charm release process. The first priorities are executable charm tests
and an unambiguous tested-publication gate. Dependency, secret, observability,
upgrade, and scaling controls should then mature before promotion to a more
stable channel.

## Methodology and limitations

The evidence hierarchy was: current repository configuration, source, tests,
and workflows; current Canonical documentation; then explicitly labelled
inference. The repository review covered `charm/charmcraft.yaml`, the charm
entry point, charm requirements and test configuration, vendored charm
libraries, root dependency/test configuration and integration tests, every
file in `.github/workflows/`, and the project overview and design documents.
The upstream pages in [References](#references) were fetched on 2026-09-17.

This was a static documentation investigation. No charm or rock was packed,
no tests were run, no Juju model was deployed, and nothing was published. The
report was linted and its local links and cited line ranges were checked. The
following remain **Unverified**:

- the current Charmhub listing, revisions, channels, and publication history;
- `paas-charm` compatibility with Ops 3.x;
- metadata and behavior injected by the exact locally installed Charmcraft
  extension, because `charmcraft expand-extensions` was not run;
- deployed upgrade, scale, recovery, and observability behavior; and
- the reusable publishing workflow's interpretation of
  `integration-workflow-name`.

Upstream `latest` documentation is volatile. The checked Charmcraft `stable`
URLs redirected to the versioned **Charmcraft 4.4** documentation on the
`canonical-charmcraft-staging.readthedocs-hosted.com` host. This report records
that context rather than treating the staging hostname as a repository fact.

## Repository baseline

### Architecture and dependencies

**Observed:** `charm/charmcraft.yaml` targets Ubuntu 24.04 on amd64 and enables
the `fastapi-framework` extension
([lines 5-17](charm/charmcraft.yaml#L5-L17),
[32-33](charm/charmcraft.yaml#L32-L33)). It declares required, single S3 and
PostgreSQL integrations ([lines 60-71](charm/charmcraft.yaml#L60-L71)). The
entry point only subclasses `paas_charm.fastapi.Charm` and calls `ops.main`
([`charm/src/charm.py`, lines 10-30](charm/src/charm.py#L10-L30)). This means
most charm behavior is supplied outside that short source file.

**Observed:** `publish-token` is a required string; `admin-username` and
`admin-password` default to `admin`, and the password description explicitly
identifies it as plain config
([`charm/charmcraft.yaml`, lines 35-58](charm/charmcraft.yaml#L35-L58)). The
charm requires `ops ~= 2.17` and `paas-charm>=1.0,<2`
([`charm/requirements.txt`, lines 1-2](charm/requirements.txt#L1-L2)). The root
workload has a committed `uv.lock`, while no charm-local lock file was found.

### Test layout

**Observed:** `charm/tox.ini` defines lint, unit, static, and integration
environments, with unit and integration commands aimed at
`charm/tests/unit` and `charm/tests/integration`
([lines 10-13](charm/tox.ini#L10-L13),
[43-80](charm/tox.ini#L43-L80)). No `charm/tests/` directory exists.

**Observed:** The root project instead has application tests. Its development
dependencies specify `jubilant>=1.2` and `pytest-jubilant>=0.4`, and register an
`integration` marker
([`pyproject.toml`, lines 16-22](pyproject.toml#L16-L22),
[49-54](pyproject.toml#L49-L54)). The deployed suite uses the
`pytest-jubilant` `juju` fixture and Jubilant API, builds or reuses charm/rock
artifacts, deploys the full stack, and marks its test module as integration
([`tests/integration/conftest.py`, lines 1-15](tests/integration/conftest.py#L1-L15),
[56-108](tests/integration/conftest.py#L56-L108),
[`tests/integration/test_publish_flow.py`, lines 15-21](tests/integration/test_publish_flow.py#L15-L21)).

### CI and publishing

**Observed:** Four workflows exist:

- `test.yaml` builds charm/rock artifacts and runs the root unit suite with a
  PostgreSQL service; it has no charm lint, static, charm unit, or Juju
  integration job ([lines 11-57](.github/workflows/test.yaml#L11-L57)).
- `automatic-doc-checks.yml` delegates documentation checks to a reusable
  workflow ([lines 15-25](.github/workflows/automatic-doc-checks.yml#L15-L25)).
- `publish-docs.yaml` manually builds and publishes the Sphinx documentation
  ([lines 19-56](.github/workflows/publish-docs.yaml#L19-L56)).
- `publish-edge.yaml` runs on every push to `main`, invokes a reusable release
  workflow, selects `latest/edge`, and passes
  `integration-workflow-name: test.yaml`
  ([lines 3-7](.github/workflows/publish-edge.yaml#L3-L7),
  [10-24](.github/workflows/publish-edge.yaml#L10-L24)).

**Observed:** The reusable artifact build and publication workflows are pinned
to full commit SHAs, but `actions/checkout` and `astral-sh/setup-uv` in local
jobs use major-version tags. No `.github/dependabot.yml` or
`.github/dependabot.yaml` was found.

## Development practices

### Keep extension-based charm code small, but make generated behavior visible

**Supported:** Charmcraft's FastAPI extension supplies configuration,
relations, environment mapping, proxy handling, observability endpoints, and
secret-option behavior. Ops testing can expand extension metadata when loading
the charm specification. Extension use reduces custom orchestration code, but
the expanded contract still needs review and tests.

**Observed alignment:** The repository follows the 12-factor extension model
and keeps its subclass deliberately small. **Unverified:** without extension
expansion and runtime tests, this investigation cannot attribute every packed
endpoint or lifecycle behavior to this revision. Review expanded metadata when
Charmcraft changes, and test the contract rather than assuming inherited
behavior. See the upstream
[FastAPI extension reference](https://documentation.ubuntu.com/charmcraft/stable/reference/extensions/fastapi-framework-extension/)
for details.

### Constrain and lock dependencies deliberately

**Supported:** Canonical recommends a compatible Ops constraint that can
receive patched releases, `ops~=3.0` except when Ubuntu 20.04/Python 3.8 support
requires the 2.23 LTS, and committing exact dependencies in a lock file. The
tool-version table permits Ops 2.x or 3.x on Ubuntu 24.04, while recommending
the latest supported tool version where possible.

**Observed alignment:** `ops ~= 2.17` is constrained, but is behind both the
supported Ops 2.23 LTS line and current Ops 3.x. PyPI and the Ops release page
reported 3.8.2 as current on the access date. **Inferred recommendation:**
first establish the `paas-charm` compatibility boundary, then select a
supported constraint and generate a committed charm dependency lock. This is
conditional, not a recommendation to edit the pin blindly.

### Maintain vendored charm libraries as dependencies

**Supported:** Charmcraft manages Charmhub-hosted libraries through declared
`charm-libs` and `charmcraft fetch-libs`; updating fetches the latest compatible
library revision. Libraries should be reviewed and tested like other bundled
code.

**Observed:** `charm/lib/charms/` contains S3, data platform, ingress, identity,
proxy, mail, cache, and observability-related libraries. No claim is made here
that every file is directly imported by `charm/src/charm.py` or used at
runtime. **Inferred recommendation:** record provenance/version updates,
remove genuinely unused copies only after verifying extension requirements,
and cover consumed relation contracts with tests.

### Keep credentials out of plain configuration

**Supported:** Ops delegates sensitive storage to Juju secrets, and the
FastAPI extension supports config options of type `secret` whose values are
made available to the workload. Canonical recommends not placing secrets in
logs, exceptions, or command-line arguments.

**Observed alignment:** S3 credentials are supplied through an integration and
the integration test creates a Juju secret
([`tests/integration/conftest.py`, lines 125-140](tests/integration/conftest.py#L125-L140)).
The publishing token and initial administrator password remain plain charm
string configuration, with a public `admin` default. **Inferred
recommendation:** as the PoC matures, move sensitive user-supplied values to
Juju secret-backed options, generate secure initial credentials where viable,
and retain tests that prove credentials do not enter logs.

## Testing practices

### Test charm state transitions independently of application tests

**Supported:** Canonical recommends `ops.testing.Context`, `State`, one event
transition at a time, and assertions on the resulting state. The framework can
load and expand Charmcraft extension metadata. Unit tests should cover normal,
blocked, and recovery transitions for configuration, required integrations,
secrets, leadership, and workload connectivity.

**Observed gap:** The existing root unit suite tests application behavior, not
the charm's event contract, while the configured charm unit directory is
absent. The highest-value addition is a small state-transition suite proving
initialisation, required S3/PostgreSQL behavior, config propagation, and
extension-provided status behavior.

### Preserve deployed tests and align their tooling

**Supported:** Current Canonical guidance uses Jubilant with
`pytest-jubilant`, recommends current stable major constraints, and places
integration tests under `tests/integration`. It recommends splitting a growing
suite by feature; independent modules can then run in parallel, including via
Spread.

**Observed partial alignment:** The root suite already uses Jubilant and a
module-scoped temporary model, but its minimum constraints (`jubilant>=1.2`,
`pytest-jubilant>=0.4`) are older than the examples checked upstream
(`jubilant>=1.8,<2`, `pytest-jubilant>=2,<3`). The single module covers deploy,
publish, ingress, credentials, and administrator access. **Inferred
recommendation:** validate upgrades to current stable major constraints before
changing them; split modules only when isolation or CI duration justifies it.

### Fail on actionable warnings

**Supported:** The Ops unit-test guide recommends pytest `filterwarnings =
["error"]`, with narrow ignores only for warnings outside the project's
control.

**Observed gap:** Neither root nor charm pytest configuration treats warnings
as errors. Introduce this after baselining existing warnings so the check is a
useful early signal rather than an unexplained failure.

## Continuous integration practices

### Make pull-request checks represent the charm quality gate

**Supported:** Canonical recommends automating charm lint and unit checks on
pull requests, then running integration tests in a prepared Juju environment.
For Kubernetes charms, current guidance uses Concierge and retains Jubilant
and Juju logs. Larger suites can be split into independent modules and run in
parallel.

**Observed gap:** Pull requests build artifacts and run application unit tests,
but do not execute `charm/tox.ini` checks or the deployed integration suite.
The build proves packability; it does not prove event transitions or deployed
behavior. The quality gate should eventually include charm lint/static/unit
checks and a focused Juju smoke path before publication. Parallelisation is a
later optimisation because the current deployed suite is one module.

### Make the publication gate explicit

**Observed:** Publication follows pushes to `main` and names `test.yaml` as the
integration workflow. That filename exists, but the workflow has no integration
job. **Unverified:** the external reusable workflow's matching and gating
semantics were not executed or inspected here. Consequently, it is not proven
that an integration result gates the edge release.

**Inferred recommendation:** document and test the reusable workflow contract,
give the gate an unambiguous workflow/job identity, and require the intended
build, charm-unit, and deployed-integration results before release. Preserve
`edge` as the rapid-feedback channel while this is a PoC.

### Harden and maintain CI dependencies

**Supported:** GitHub identifies full commit SHAs as the only immutable action
reference. Canonical's Ops security guidance recommends static security checks
such as Ruff and zizmor, and automated detection of outdated dependencies.

**Observed partial alignment:** Reusable charm-ci workflows are SHA-pinned and
workflow permissions are scoped, but some actions use major tags. No dependency
update configuration or workflow security scan was found. Extend SHA pinning,
add focused static/security checks, and automate reviewable updates for Python,
charm libraries, and GitHub Actions.

## Lifecycle considerations

### Promote channels based on evidence

**Supported:** Charmcraft channels combine track and risk; the default risks
are `edge`, `beta`, `candidate`, and `stable`. Canonical describes charm
maturity from local/private development through private and public Charmhub
listing to ongoing maintenance. Stable promotion should therefore represent
increasing evidence, not merely elapsed time.

**Observed:** Automation publishes only to `latest/edge`. **Inferred:** that is
appropriate for the repository's stated PoC status. A later promotion policy
should associate each risk with tested criteria, rollback expectations,
supported Juju/base combinations, and approval. **Unverified:** no conclusion
is made about channels actually open on Charmhub.

### Treat security and operations as lifecycle properties

**Supported:** Mature charms should have sensible defaults, compatible
interfaces, safe upgrades, scaling where supported, and COS integration.
Canonical also recommends Juju secrets and regular dependency updates.

**Observed:** Plain sensitive config and the `admin` default are explicit PoC
trade-offs. The extension documentation says it supplies logging, metrics, and
dashboard endpoints, and matching observability library files are vendored.
However, this repository's handwritten metadata does not show those injected
endpoints, and no deployed COS wiring was verified. Likewise, the integration
suite deploys one application unit and contains no upgrade or scale scenario.

**Inferred recommendation:** before broader release, define and test credential
rotation, restore/rollback, workload and charm refresh, multi-unit behavior,
relation loss/recovery, and telemetry. Verify that metrics are actually exposed
by the application—the extension reference notes that FastAPI metrics require
application instrumentation—rather than equating a library or relation with
working observability.

### Maintain a support matrix and update cadence

**Supported:** Base selection constrains Python, Juju, Ops, and Charmcraft.
Ubuntu 24.04 supports Ops 2.x and 3.x, and Canonical advises using the latest
supported tools where possible. Security fixes reach deployed charms only
after dependencies are re-locked, the charm is rebuilt, and units are
refreshed.

**Inferred recommendation:** state supported base/Juju combinations, schedule
dependency and charm-library review, test upgrades from the previously
released revision, and use promotion criteria to move a tested revision
through risks. This makes reproducibility and patch uptake complementary:
locks define a build, while automation proposes controlled lock updates.

## Prioritised gaps

These are directions for future work, not implementation instructions.

| Priority | Evidence-based gap | Direction and completion signal |
| --- | --- | --- |
| High | `charm/tox.ini` targets absent charm test directories. | Add focused `ops.testing` charm tests and make the configured charm unit environment pass. |
| High | Edge publication names `test.yaml`, whose jobs do not include deployed integration tests; reusable gate semantics are unverified. | Establish an explicit release gate and demonstrate that the intended deployed suite must pass before publication. |
| Medium | Ops is constrained to `~=2.17` on Ubuntu 24.04. | Verify `paas-charm` compatibility, then adopt a supported Ops line and prove it with tests. |
| Medium | Charm lint/static environments exist but are not run by CI. | Add them to pull-request checks and keep them green. |
| Medium | No repository dependency-update configuration was found. | Automate reviewable updates for Python, charm libraries, and actions, with tests as the merge gate. |
| Medium | The publish token and initial admin password are plain string config; `admin` is the password default. | During maturation, use Juju secret-backed input and safe credential lifecycle behavior, verified without secret leakage. |
| Low | Root Jubilant/pytest-jubilant minimums predate current upstream examples. | Validate and adopt current stable major constraints when compatibility permits. |
| Low | Pytest warnings are not errors. | Baseline warnings, enable failure on warnings, and retain only narrow justified ignores. |
| Low | Automated charm publication targets only `latest/edge`. | Retain for PoC; define evidence-based promotion only when wider support is intended. |

## Claim and evidence appendix

| ID | Label | Claim | Evidence |
| --- | --- | --- | --- |
| C1 | Observed | The charm adopts the 12-factor FastAPI extension on Ubuntu 24.04/amd64. | `charm/charmcraft.yaml` lines 5-17 and 32-33. |
| C2 | Observed / Supported / Unverified | The repository pins `ops ~= 2.17`; Canonical recommends `ops~=3.0` except for the Ubuntu 20.04 case, but `paas-charm` compatibility is unverified. | `charm/requirements.txt` lines 1-2; Ops security and tool-version pages. |
| C3 | Observed | Charm tox points to unit and integration paths, but `charm/tests/` is absent. | `charm/tox.ini` lines 10-13 and 43-80; repository tree inspection. |
| C4 | Observed / Supported | Root integration tests use Jubilant and pytest-jubilant; declared minimums are 1.2 and 0.4, while current guidance examples use 1.8/2.x constraints. | `pyproject.toml` lines 16-22; integration test imports; Ops integration-test guide. |
| C5 | Observed / Supported | Repository pytest configuration does not fail on warnings; Canonical recommends doing so. | Both `pyproject.toml` files; Ops unit-test guide. |
| C6 | Observed | CI builds artifacts and runs application unit tests, but no charm lint/static/unit or Juju integration job. | `.github/workflows/test.yaml` lines 11-57. |
| C7 | Observed / Unverified | `publish-edge.yaml` names the existing `test.yaml`, but that workflow lacks an integration job; the reusable workflow's interpretation of the input is unverified. | `.github/workflows/publish-edge.yaml` lines 10-24; `.github/workflows/test.yaml` lines 11-57. |
| C8 | Observed | Main-branch pushes invoke publication to `latest/edge`. | `.github/workflows/publish-edge.yaml` lines 3-7 and 18-22. |
| C9 | Inferred | The charm is at PoC/early maturity rather than demonstrated mature-operation status. | README lines 3-7; missing charm tests and operational lifecycle scenarios; Ops maturity model. |
| C10 | Observed / Supported | Sensitive token/password values are plain string config; Canonical recommends Juju secrets for sensitive data. | `charm/charmcraft.yaml` lines 35-58; Ops secrets and security pages. |
| C11 | Observed / Supported | No Dependabot configuration was found; Canonical recommends automated outdated-dependency detection. | Repository tree inspection; Ops security page. |
| C12 | Supported | Ops 3.8.2 was the current PyPI/GitHub release on 2026-09-17. | PyPI project metadata and canonical/operator release page, accessed 2026-09-17. |
| C13 | Observed / Unverified | Observability libraries are vendored and the extension documents injected endpoints, but endpoint expansion, application metrics instrumentation, and deployed COS wiring were not verified. | `charm/lib/charms/{grafana_k8s,loki_k8s,prometheus_k8s,tempo_coordinator_k8s}/`; FastAPI extension reference. |

## References

### Repository files

- [`README.md`](README.md), especially lines 3-7, 39-40, and 103-120.
- [`DESIGN.md`](DESIGN.md), especially lines 97-118, 152-167, 299-327,
  and 329-355.
- [`charm/charmcraft.yaml`](charm/charmcraft.yaml), lines 5-71.
- [`charm/src/charm.py`](charm/src/charm.py), lines 10-30.
- [`charm/requirements.txt`](charm/requirements.txt), lines 1-2.
- [`charm/pyproject.toml`](charm/pyproject.toml), lines 1-41.
- [`charm/tox.ini`](charm/tox.ini), lines 4-80.
- [`pyproject.toml`](pyproject.toml), lines 16-54.
- [`tests/integration/conftest.py`](tests/integration/conftest.py), lines
  1-15, 56-108, and 111-175.
- [`tests/integration/test_publish_flow.py`](tests/integration/test_publish_flow.py),
  lines 1-21 and 87-303.
- [`.github/workflows/test.yaml`](.github/workflows/test.yaml), lines 1-57.
- [`.github/workflows/publish-edge.yaml`](.github/workflows/publish-edge.yaml),
  lines 1-24.
- [`.github/workflows/automatic-doc-checks.yml`](.github/workflows/automatic-doc-checks.yml),
  lines 1-25.
- [`.github/workflows/publish-docs.yaml`](.github/workflows/publish-docs.yaml),
  lines 1-56.

### Upstream sources

All web sources below were accessed **2026-09-17**.

- [Ops documentation](https://documentation.ubuntu.com/ops/latest/).
- [Write unit tests for a charm](https://documentation.ubuntu.com/ops/latest/howto/write-unit-tests-for-a-charm/).
- [State-transition testing](https://documentation.ubuntu.com/ops/latest/explanation/state-transition-testing/).
- [Write integration tests for a charm](https://documentation.ubuntu.com/ops/latest/howto/write-integration-tests-for-a-charm/).
- [Set up continuous integration for a charm](https://documentation.ubuntu.com/ops/latest/howto/set-up-continuous-integration-for-a-charm/).
- [Charm maturity](https://documentation.ubuntu.com/ops/latest/explanation/charm-maturity/).
- [Ops security](https://documentation.ubuntu.com/ops/latest/explanation/security/).
- [Tool versions](https://documentation.ubuntu.com/ops/latest/explanation/versions/).
- [Manage secrets](https://documentation.ubuntu.com/ops/latest/howto/manage-secrets/).
- [Manage libraries with Ops](https://documentation.ubuntu.com/ops/latest/howto/manage-libraries/).
- [FastAPI framework extension](https://documentation.ubuntu.com/charmcraft/stable/reference/extensions/fastapi-framework-extension/).
- [Manage charm libraries](https://documentation.ubuntu.com/charmcraft/stable/howto/manage-libraries/).
- [Manage channels](https://documentation.ubuntu.com/charmcraft/stable/howto/manage-channels/).
- [Ops releases on PyPI](https://pypi.org/project/ops/).
- [Ops releases on GitHub](https://github.com/canonical/operator/releases).
- [GitHub Actions secure use reference](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions).

The three Charmcraft `stable` links above redirected on the access date to
versioned Charmcraft 4.4 pages hosted at
`canonical-charmcraft-staging.readthedocs-hosted.com/4/`.
