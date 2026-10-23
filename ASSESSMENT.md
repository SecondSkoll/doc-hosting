# Documentation Hosting: Engineering Effort and Infrastructure Assessment

## Summary

Assuming “this solution” refers to the documentation-hosting platform in this repository—FastAPI, Django/PostgreSQL, S3/MinIO, and Juju/Kubernetes—**I estimate 25–50 engineer-days to take the existing PoC to a modest production deployment**.

That is approximately **5–10 weeks for one experienced engineer**, or **3–6 weeks with two engineers** where application and infrastructure work can run in parallel.

These are planning estimates based on the implementation and recommendations in [README.md](README.md) and [DESIGN.md](DESIGN.md), not measured delivery velocity or capacity benchmarks.

## 1. Engineering effort

### Remaining work: existing PoC → production

The repository already contains the core publishing and serving functionality, administration, redirects, deployment automation, and test suites. The estimate below focuses on production readiness.

| Workstream | Estimated effort |
|---|---:|
| Database backups/PITR, object versioning, restore testing | 5–10 person-days |
| TLS, security configuration, secrets handling | 3–6 person-days |
| Multi-instance deployment and production database/object-storage integration | 5–10 person-days |
| CDN/cache integration and invalidation policy | 3–8 person-days |
| Monitoring, logging, and alerting | 3–6 person-days |
| Load/soak testing, capacity validation, operational runbooks | 5–10 person-days |
| **Total, rounded** | **25–50 person-days** |

### If starting from scratch

| Delivery scope | Engineering effort | Elapsed time: one engineer |
|---|---:|---:|
| Reproduce the current PoC | 78–125 person-days | 16–25 weeks |
| Complete production-ready solution, including hardening above | **103–175 person-days** | **21–35 weeks** |

**Assumptions:** an experienced engineer familiar with Python and the Canonical deployment stack, stable requirements, and timely access to infrastructure. Per-user publisher identity and automatic stale-content cleanup are excluded; together, those could add approximately **10–20 person-days**.

## 2. Infrastructure resources

Here, **RAM means working memory**; **storage means persistent disk or object storage**. All figures below are suggested starting allocations, not measured consumption or verified minimums.

### Pilot / development deployment

A single Linux host running MicroK8s, Juju, the application, PostgreSQL, and MinIO:

| Resource | Planning allocation |
|---|---|
| CPU | **4–8 vCPU** |
| RAM | **8 GB low-end deploy-only assumption; 16 GB if building on the same host** |
| Disk | **60 GB baseline**, plus documentation content and database/registry growth |
| Build headroom | Allow approximately 2 vCPU, 4 GB RAM, and 10–20 GB temporary disk during builds |

The disk is shared: local object storage and database volumes occupy the same host disk. This single-host setup is **not highly available**.

### Modest production deployment

**Assumed workload:** a few hundred documentation projects, tens of publishes per day, and approximately 50–200 reader requests/second at a CDN edge. Origin demand depends heavily on cache effectiveness.

| Component | CPU | RAM | Persistent storage |
|---|---:|---:|---|
| Kubernetes cluster: 3 nodes | 4 vCPU/node | 8–16 GB/node | Node disks for OS, images, and logs; sized separately |
| **Cluster provisioned total** | **12 vCPU** | **24–48 GB** | Excludes managed database/object storage |
| API: 2–3 replicas, **within cluster above** | 0.5–1 vCPU/replica | 0.5–1 GB/replica | Primarily ephemeral |
| Managed PostgreSQL, separate | 2 vCPU | 4–8 GB | 20–50 GB SSD, plus backup retention |
| Database standby, if HA required | Additional 2 vCPU | Additional 4–8 GB | Additional 20–50 GB |
| Managed S3-compatible storage | Provider-managed | Provider-managed | **100–500 GB initial allowance**, including retention/versioning overhead |

Also allow for **TLS ingress/load balancing, a CDN, backup storage, and monitoring**. The production outline assumes managed object storage; self-hosted, highly available MinIO would require additional storage nodes and operational effort.

## 3. Confidence and outstanding validation

- **Effort:** moderate confidence in the work breakdown; lower confidence in absolute duration without team-velocity data.
- **Infrastructure:** provisional sizing only. The repository does not define fixed CPU/RAM allocations or provide load measurements.
- Test suites exist, but their **pass status was not verified** for this estimate.
- Traffic, content volume, retention, availability targets, and recovery requirements should be confirmed before committing to a delivery date or infrastructure budget.
