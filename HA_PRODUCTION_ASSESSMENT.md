# Investigation Report: High-availability production deployment

## Executive Summary

This repository is a **single-node proof of concept, not a high-availability production deployment**. A production deployment would need resilient Kubernetes and ingress, at least two API replicas, highly available PostgreSQL and S3-compatible storage, TLS, backups, monitoring, and a production release process.

The most important application change is publication consistency. In a local experiment, a partially uploaded replacement page became visible **before finalization** and remained visible **after finalization failed**. Adding replicas or a CDN would not fix that behavior; it needs a publication-design change before production rollout.

**Planning estimate:** approximately **8–14 calendar weeks** and **16–28 engineer-weeks** for a single-region, multi-zone deployment using existing managed database and object-storage services. This is a scoping estimate, not a measured delivery time. Self-hosting HA PostgreSQL and object storage would add substantial work.

## Scope and Environment

- **Question:** Likely engineering effort and infrastructure to deploy this solution with high availability.
- **Repository state during investigation:** Commit `23a5629`; Linux x86-64 container, Python 3.12.3. The local environment had a Python virtual environment, but no usable MicroK8s deployment was established for this investigation.
- **Relevant application versions:** Django 5.2.17, FastAPI 0.141.1, boto3 1.43.89, psycopg 3.3.5, uvicorn 0.52.4.
- **Assumed target:** One production region, multiple failure zones, managed HA PostgreSQL and durable S3-compatible storage, with an existing platform team able to provision those services. No traffic, data-volume, RTO, or RPO target was supplied.
- **Excluded:** An actual production deployment, zone-failure test, capacity benchmark, and changes to external infrastructure.

The repository’s documented deployment instead uses one MicroK8s node, host-path storage, one API unit, local MinIO, PostgreSQL, and Traefik. It explicitly identifies HA, backups, TLS, and monitoring as work not yet configured ([DESIGN.md](DESIGN.md), lines 69–118 and 357–413).

## Method

I inspected the application, charm and rock definitions, deployment script, CI, and operational documentation. I then:

1. Ran the local unit suite against its SQLite fallback: **268 passed, 1 skipped** in 132 seconds. The PostgreSQL-specific concurrency test was not exercised.
2. Used a local FastAPI test client, temporary SQLite database, and mocked S3 bucket to publish an initial page, begin a replacement upload, upload only one replacement object, and attempt finalization.
3. Simulated an S3 read failure to compare `/health` with a documentation request.

These are application-behavior tests, **not** a multi-node HA or real-S3 compatibility test.

## Findings

### 1. Publishing can change live content without a successful publication

- **Observation:** The initially served page contained `old`. Uploading a replacement `index.html` to the same key changed the served response to `new` before finalization. Finalization returned **409** because another declared file was missing; the served page still contained `new`.
- **Evidence:** Local sequence: `before-new-upload: 200 old` → `during-incomplete-upload: 200 new` → `incomplete-finalize: 409` → `after-failed-finalize: 200 new`. The upload URL targets the publication’s live key prefix, while finalization verifies objects and updates metadata afterward ([services.py](doc_hosting/registry/services.py), lines 389–406 and 477–550; [server.py](doc_hosting/server.py), lines 310–337).
- **Interpretation:** Database finalization is atomic, but replacement of the served S3 tree is not. A failed or interrupted publish can leave readers seeing an inconsistent build. Prefer immutable, build-specific object prefixes and a database-controlled pointer switch; test concurrent reads, retries, rollback, and cleanup before adding a cache.
- **Confidence:** **High** for the demonstrated local behavior; real storage and CDN behavior still require testing.

### 2. The supplied deployment has multiple single points of failure

- **Observation:** The deployment provisions one API unit on single-node MicroK8s with host-path storage and a local registry; the script deploys MinIO, PostgreSQL, and Traefik without an HA topology ([DESIGN.md](DESIGN.md), lines 69–118 and 408–413; [deploy.py](scripts/deploy.py), lines 972–1048).
- **Evidence:** The application reads PostgreSQL metadata and fetches documentation bytes from S3 on the serving path ([server.py](doc_hosting/server.py), lines 284–337). The documented local stack has no backup or restore mechanism ([DESIGN.md](DESIGN.md), lines 329–376).
- **Interpretation:** Two API replicas alone would not provide availability through node, ingress, database, or storage failure. The image registry must also be reachable and durable for recovery and rollout; the current `localhost:32000` image location is local-development wiring, not a production distribution plan ([deploy.py](scripts/deploy.py), lines 64–75).
- **Confidence:** **High** for the deployed design; no cluster failover was run.

### 3. Current health and tests do not establish production readiness

- **Observation:** `/health` returned **200** during a simulated S3 read failure, while a documentation request failed. The endpoint performs no dependency check ([server.py](doc_hosting/server.py), lines 205–208).
- **Evidence:** Local probe: `health-with-storage-failure: 200`; `serve-with-storage-failure: RuntimeError simulated S3 failure`. CI runs unit tests against PostgreSQL 16, but does not run the Juju integration suite; the deployment selects PostgreSQL `14/stable` ([test.yaml](.github/workflows/test.yaml), lines 24–57; [deploy.py](scripts/deploy.py), lines 55–63).
- **Interpretation:** Keep `/health` as liveness if desired, but add an appropriate readiness signal and external end-to-end checks. Test the **chosen production database version and S3 provider**, plus node loss, dependency loss, restore, and rolling upgrades.
- **Confidence:** **High** for health behavior and CI configuration; production failure handling remains unmeasured.

### 4. Production security and operations require separate work

- **Observation:** The PoC uses plain HTTP, defaults the initial admin credentials to `admin`/`admin`, and accepts sensitive values as plain charm config. Its helper prints credential-bearing command arguments and writes a credential-bearing environment file ([charmcraft.yaml](charm/charmcraft.yaml), lines 35–58; [deploy.py](scripts/deploy.py), lines 86–119 and 978–1079).
- **Evidence:** The repository calls out the HTTP and credential trade-offs, absent monitoring, and absence of backups ([DESIGN.md](DESIGN.md), lines 299–323 and 351–404). Serving loads object bytes into memory rather than streaming them ([storage.py](doc_hosting/storage.py), lines 60–68; [server.py](doc_hosting/server.py), lines 154–165).
- **Interpretation:** Production work includes TLS, restricted admin access, secret handling and rotation, logging/metrics/alerts, backup and restore drills, and load testing—particularly for large files and high read concurrency.
- **Confidence:** **High** for code and configuration findings; required capacity depends on workload.

## Risks and Edge Cases

- **Direct uploads need two reachable endpoints:** publishers call the API and then use S3 URLs signed by it. An internal-only storage endpoint in those URLs will not work for an external publisher ([deployment guide](docs/how-to/deploy-the-poc-locally.rst), lines 98–103).
- **Large publishes:** uploads are sequential and URLs/sessions default to 900 seconds; build size and network latency can exhaust that window ([publish.py](scripts/publish.py), lines 148–171; [settings.py](doc_hosting/settings.py), line 25).
- **Cache correctness:** redirect state is cached per process for up to 30 seconds by default; documentation caching and invalidation are not implemented as a production topology ([DESIGN.md](DESIGN.md), lines 221–232 and 381–390).
- **Recovery consistency:** PostgreSQL metadata and bucket contents must be restored coherently. Current-build publication rows do not themselves preserve prior object trees ([DESIGN.md](DESIGN.md), lines 192–225 and 363–376).
- **Compatibility:** the rock and charm target amd64; the example deploys MinIO from an edge channel. Neither establishes support for a proposed production provider ([rockcraft.yaml](rockcraft.yaml), lines 4–19; [deploy.py](scripts/deploy.py), lines 55–63).

## Conclusion and Recommendations

### Indicative infrastructure

For the assumed **single-region, multi-zone** target, provision:

| Layer | Starting requirement—not a capacity benchmark |
| --- | --- |
| Orchestration | A production Kubernetes cluster spanning at least three failure zones, with sufficient worker capacity to lose one zone; a supported Juju controller/model if retaining the charm workflow. |
| Application | At least two API replicas on separate nodes/zones, ingress or load balancer with TLS, rollout and disruption controls, and health/readiness checks. |
| Metadata | HA PostgreSQL with automated backups, point-in-time recovery, tested restore, and defined failover behavior. |
| Content | Durable S3-compatible storage with bucket versioning, recovery policy, and an endpoint reachable from both API and publishers; validate checksums, presigned PUTs, and `HEAD` behavior against the chosen provider. |
| Supply chain | A durable image registry, pinned artifacts, promotion/rollback process, and secret distribution without the PoC credential file. |
| Operations | Metrics, logs, alerting, synthetic publish-and-read checks, runbooks, restore drills, and load/failure testing. |

CPU, memory, database connections, storage capacity, object-request rate, network egress, and CDN need **measurement from expected traffic and build sizes**; this investigation does not justify numeric sizing or cost claims.

### Indicative engineering effort

The ranges below are **planning allowances in engineer-weeks**, with overlapping workstreams; they are not results measured in the container.

| Workstream | Estimate |
| --- | ---: |
| Requirements, SLO/RTO/RPO, architecture and provider compatibility spike | 1–2 |
| Production cluster/Juju integration, registry, ingress and releases | 3–5 |
| HA database/storage integration, backups and restore validation | 3–5 |
| Immutable publication/rollback design and implementation | 3–5 |
| TLS, credentials, admin exposure and security review | 2–4 |
| Observability, load/failover tests, runbooks and cutover | 4–7 |
| **Total** | **16–28 engineer-weeks** |

With parallel platform and application work, allow **8–14 calendar weeks**, subject to procurement and review lead times. If the organization must build and operate **its own** HA PostgreSQL and S3-compatible clusters rather than use established services, budget additional platform engineering and ongoing on-call ownership; the table does not include that work.

**Recommended order:** agree on availability and recovery targets; validate the chosen PostgreSQL/S3 integration; fix publication atomicity; build the resilient deployment and release path; then prove backup/restore, zone loss, dependency failure, and rolling upgrades before exposing production traffic.

## Limitations and Open Questions

No actual HA cluster, real MinIO or managed S3 endpoint, PostgreSQL failover, TLS ingress, load generator, or production traffic was used. The local unit run used SQLite; its skipped test is the PostgreSQL-specific concurrency test. Estimates will change materially with traffic, document sizes, publisher locations, compliance requirements, provider choice, and required RTO/RPO. No external infrastructure was changed.

## Local Changes

During the investigation, no packages were installed and no repository files were edited. A disposable local probe script and SQLite database were created under `/tmp/opencode` and removed. The pre-existing modified `docs/reference/components.rst`, untracked `charm-development-best-practices.md`, and credential-bearing local environment file were left untouched. **For this follow-up request, this report was added at `HA_PRODUCTION_ASSESSMENT.md`.**
