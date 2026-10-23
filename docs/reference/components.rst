Components
==========

Application
-----------

``app.py`` exposes the FastAPI application. It provides health, direct-upload,
and version endpoints, mounts Django admin at ``/manage/``,
resolves redirects, and serves content from S3. Django ORM services hold
control-plane rules and apply migrations at process startup; PostgreSQL
migration runs are serialized with an advisory lock.

Component relationships
-----------------------

The deployment separates control-plane metadata from documentation bytes.
``doc-hosting-api`` is the boundary between the two: it is the only deployed
application that uses both PostgreSQL and S3. Publishers and readers do not
access PostgreSQL, while publishers receive temporary, object-specific upload
URLs rather than the S3 credentials held by the API.

.. code-block:: text

   publisher / CI                         reader                 staff operator
          |                                  |                         |
          | begin, finalize                  | GET published page      | /manage/
          v                                  v                         v
   +--------------------------------------------------------------------------+
   | doc-hosting-api: FastAPI serving and upload API + Django admin/services |
   +--------------------------------------------------------------------------+
          | SQL metadata                 | S3 operations              ^
          v                              v                            |
   postgresql-k8s                      MinIO <--- credentials --- s3-integrator
   (control plane)                    (content plane)       (s3 integration)
          ^
          |
   migrations, project/publication state, redirects, audit events

   traefik-k8s -- ingress --> doc-hosting-api

The relationships have distinct responsibilities:

* **API to PostgreSQL:** Django stores projects, the current publication for
  each enabled language/version combination, upload-session state, redirects,
  long-running migration state, and audit events. PostgreSQL is not used to
  store documentation files.
* **API to S3:** the API signs direct uploads, verifies the uploaded objects,
  and reads files while serving pages. Object keys are derived from each
  project's root and active layout, so the API consults the project metadata
  before mapping a request URL to a key.
* **S3 integrator to API and MinIO:** ``s3-integrator`` is configured with the
  MinIO endpoint, bucket, and a Juju secret containing credentials. Its ``s3``
  integration supplies those settings to ``doc-hosting-api``; it is not in the
  reader or upload-byte path. MinIO stores the bucket objects.
* **Traefik to API:** the optional ``ingress`` integration exposes the API to
  readers. Traefik forwards the public request after stripping the per-app
  ingress path prefix. It does not serve documentation from MinIO directly.
* **Publisher to API and S3:** ``scripts/publish.py`` first asks the API to
  begin an upload, then PUTs each file directly to the returned presigned S3
  URL, and finally asks the API to finalize it. Only the API holds the
  long-lived S3 connection settings; the publisher uses the publish token and
  project secret for API calls.

For the complete publication sequence, see :doc:`http-api`; for object-key
layouts and the control-plane records, see :doc:`storage-layout`.

Deployment services
-------------------

``scripts/deploy.py`` deploys these applications in the ``doc-hosting`` model:

.. list-table::
   :header-rows: 1

   * - Application
     - Role
   * - ``doc-hosting-api``
     - FastAPI serving/API layer and Django management interface.
   * - ``postgresql-k8s`` (``14/stable``)
     - Metadata and audit database through the ``postgresql`` integration.
   * - ``minio`` (``latest/edge``)
     - S3-compatible documentation content storage.
   * - ``s3-integrator`` (``2/stable``)
     - Supplies endpoint, bucket, and credentials through the ``s3`` integration.
   * - ``traefik-k8s`` (``latest/stable``)
     - Publishes the API through the per-app ``ingress`` integration.

Rock and charm
--------------

``rockcraft.yaml`` builds an amd64, bare-base FastAPI rock using Ubuntu 24.04 LTS
as its build base. It includes ``app.py``, ``manage.py``, and ``doc_hosting/``.
The ``doc-hosting-api`` charm uses the ``fastapi-framework`` extension and
requires one S3 and one PostgreSQL integration. It also supports one optional
Traefik-compatible ``ingress`` integration.

Automation
----------

``scripts/deploy.py`` provides ``setup``, ``build``, ``deploy``, ``all``, and
``teardown``. ``scripts/publish.py`` computes a file manifest, authenticates to
the API, uploads the files through the returned presigned URLs, and asks the
API to verify and register the publication. It requires the API token and
project secret, but holds no S3 credentials. The publish workflow runs on
manual dispatch. CI runs unit tests against PostgreSQL and declares an
artifact-build job.

These declarations describe configured behavior, not a local build result.
See :doc:`../how-to/run-tests` for the latest validation boundaries.
