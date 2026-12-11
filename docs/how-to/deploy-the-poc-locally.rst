Deploy the proof of concept locally
===================================

Deploy MinIO, PostgreSQL, and the API on local Juju/MicroK8s, sign in to the
auto-provisioned admin console, publish this documentation, and verify it.

Prerequisites
-------------

Use a Linux amd64 host with ``sudo``, snapd, Git, and ``uv``. Run setup in an
interactive terminal and do not run the complete script as root.

.. warning::

   This deployment uses plain HTTP. Keep services and port forwards on a
   trusted machine. Do not expose its bearer token, project secret, admin
   session, or S3 credentials.

Set up, build, and deploy
-------------------------

.. code-block:: bash

   uv sync --dev
   uv run scripts/deploy.py all

``all`` runs ``setup``, ``build``, and ``deploy``. Setup installs the required
snaps, initializes LXD when needed, enables MicroK8s host-path storage,
registry, DNS, and MetalLB, and bootstraps ``doc-hosting-controller``. MetalLB
gives the Traefik ingress a load-balancer address; the address range defaults
to ``10.64.140.43-10.64.140.49`` and can be overridden with the
``DOC_HOSTING_METALLB_POOL`` environment variable. If setup adds
your account to ``snap_microk8s``, log out and in, then rerun it.

An existing MicroK8s installation must already use Kubernetes 1.34. Setup does
not upgrade it. The deployment creates the ``doc-hosting`` model and deploys
MinIO, ``s3-integrator`` track 2, ``postgresql-k8s`` track 14,
``traefik-k8s``, and ``doc-hosting-api``. It integrates S3, PostgreSQL, and
Traefik (per-app ingress for ``doc-hosting-api``) and waits for all five
applications.

The generated ``.juju-deploy.env`` contains credentials and endpoints,
including ``PROJECT_SECRET``, ``ADMIN_URL``, and ``INGRESS_URL`` (the URL
Traefik publishes for the API). Restrict access to it.

If deployment timed out waiting for Traefik's URL, recover the file from the
already deployed model **on the deployment host**, without re-running deploy
or changing its publish token. If ``docs`` has never been published, run::

   uv run scripts/recover_deploy_env.py --allow-missing-ingress --new-project-secret

If ``docs`` was previously published, its shared secret is not recoverable
from Juju: restore the original from a secure backup instead::

   uv run scripts/recover_deploy_env.py --allow-missing-ingress \
     --project-secret-file /path/to/saved-project-secret

The secret file should contain just the original secret. The recovery script
does not verify or create the S3 bucket, and an empty ``INGRESS_URL`` means
Traefik has not yet published one. After fixing ingress, refresh the file with
``uv run scripts/recover_deploy_env.py --overwrite``. The script refuses to
overwrite an existing file without that flag and writes it with mode 0600.
Keep the file and the recovered credentials private. Verify storage
reachability and bucket existence before publishing.

Sign in to the admin console
----------------------------

The superuser is created automatically when the application starts, from the
charm's ``admin-username`` and ``admin-password`` options. Their defaults are
``admin``/``admin``, so the generated ``ADMIN_URL`` is usable immediately
after deployment. No action, SSH session, or management command is required.

The deployment helper uses the defaults. If you deploy the charm directly
instead, pass different initial credentials to the initial ``juju deploy`` so
they are present before the application starts:

.. code-block:: bash

   uv run juju deploy -m doc-hosting \
     ./charm/doc-hosting-api_amd64.charm doc-hosting-api \
     --resource app-image=localhost:32000/doc-hosting-api:0.1 \
     --config admin-username=ops \
     --config admin-password=initial-password

The password is a plain charm configuration value visible to authorized Juju
operators. Do not use a long-lived password as the initial value.

Creation happens once: later changes to these options never reset an existing
account, so do not use ``juju config`` to rotate its password. A password
changed in the admin interface survives restarts and redeploys. Change the
default password after the first login via
**/manage/ → Users → admin → change password**.

Before exposing the admin through an ingress, configure the public host and
HTTPS origin:

.. code-block:: bash

   uv run juju config -m doc-hosting doc-hosting-api \
     allowed-hosts=docs.example.com \
     csrf-trusted-origins=https://docs.example.com

Terminate TLS at the ingress. Open the generated ``ADMIN_URL`` and sign in.

Reach and verify the services
-----------------------------

Read ``API_URL`` and ``INGRESS_URL`` from the generated file and set them in
your shell without executing the file as shell code. Then check health through
both the in-cluster API address and Traefik:

.. code-block:: bash

   uv run curl "$API_URL/health"
   uv run curl "$INGRESS_URL/health"

The response is ``{"status":"ok"}``. Direct upload requires both the API and
the S3 endpoint embedded in its presigned URLs to be reachable from the
publishing machine. If cluster addresses are unreachable, use a trusted host
with cluster access or expose both services securely. This API port forward is
useful for health and management checks, but changing the publisher's
``S3_ENDPOINT`` does not rewrite URLs signed by the API:

.. code-block:: bash

   microk8s kubectl -n doc-hosting port-forward svc/minio 9000:9000

Keep this commands running in another terminal while you publish.

Publish and verify
------------------

Run these commands from a machine that can reach ``API_URL`` and the storage
host in the API's presigned URLs:

.. code-block:: bash

   uv run --group docs sphinx-build -b dirhtml docs docs/_build/dirhtml
   uv run scripts/publish.py --env-file .juju-deploy.env \
     --build-dir docs/_build/dirhtml
   uv run curl "$API_URL/docs/en/latest/"
   uv run curl "$INGRESS_URL/docs/en/latest/"
   uv run curl "$API_URL/api/v1/versions?root_path=docs"

The first publication claims ``docs`` using the generated project secret. See
:doc:`publish-documentation` for other roots and layouts.

Tear down
---------

.. code-block:: bash

   uv run scripts/deploy.py teardown
   uv run scripts/deploy.py teardown --controller

The first command destroys the model and its storage. The second also destroys
the controller and can remove a verified orphaned controller namespace. Delete
``.juju-deploy.env`` securely after teardown.

Troubleshoot
------------

* Inspect blocked applications with ``uv run juju status -m doc-hosting`` and
  ``uv run juju debug-log -m doc-hosting``.
* Keep both port forwards running and override both host-side endpoints.
* After MicroK8s group membership changes, log out and in.
* Resume an interrupted controller setup only after following the diagnostics
  printed by the script.

This deployment procedure was not executed in the latest sandbox review
because snapd and Juju were unavailable. Its command and configuration names
were checked against ``scripts/deploy.py`` and the charm declaration.
