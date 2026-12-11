#!/usr/bin/env python3
"""Recover .juju-deploy.env from an existing deployment without changing Juju.

Run on the deployment host: uv run scripts/recover_deploy_env.py
If Traefik has not published a URL yet, pass --allow-missing-ingress and
rerun with --overwrite after ingress is fixed. A project's shared secret is
not recoverable from Juju: supply --project-secret-file PATH to restore it,
or --new-project-secret ONLY if the docs root has never been claimed.
"""

from __future__ import annotations

import argparse
import os
import pathlib
import secrets
import sys
import tempfile

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import deploy


def existing_value(path: pathlib.Path, name: str) -> str | None:
    if not path.exists():
        return None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(f"{name}="):
            return line.partition("=")[2] or None
    return None


def required_config(app: str, name: str) -> str:
    config = deploy.run_json(
        ["juju", "config", app, "--format=json", "-m", deploy.MODEL]
    )
    value = deploy.config_value(config, name)
    if not value:
        raise deploy.DeployError(f"{app} config {name!r} is empty")
    return value


def choose_project_secret(
    output: pathlib.Path, secret_file: pathlib.Path | None, generate: bool
) -> str:
    stored = existing_value(output, "PROJECT_SECRET")
    restored = secret_file.read_text(encoding="utf-8").strip() if secret_file else None
    if secret_file and not restored:
        raise deploy.DeployError("project secret file is empty")
    if stored and restored and stored != restored:
        raise deploy.DeployError("existing PROJECT_SECRET differs from the supplied file")
    if stored or restored:
        return stored or restored or ""
    if generate:
        return secrets.token_urlsafe(24)
    raise deploy.DeployError(
        "PROJECT_SECRET cannot be read from Juju. Restore it with "
        "--project-secret-file PATH, or use --new-project-secret only if "
        "the docs root has never been claimed."
    )


def write_private_env(path: pathlib.Path, values: dict[str, str], overwrite: bool) -> None:
    if path.is_symlink() or (path.exists() and not overwrite):
        raise deploy.DeployError(
            f"refusing to replace {path}; use --overwrite for a regular file"
        )
    for name, value in values.items():
        if "\n" in value or "\r" in value:
            raise deploy.DeployError(f"{name} contains a newline; refusing to write it")

    temporary: pathlib.Path | None = None
    try:
        fd, filename = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
        temporary = pathlib.Path(filename)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write("".join(f"{key}={value}\n" for key, value in values.items()))
        if path.exists() and not overwrite:
            raise deploy.DeployError(f"refusing to replace {path}")
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def recover(
    output: pathlib.Path,
    *,
    overwrite: bool = False,
    allow_missing_ingress: bool = False,
    secret_file: pathlib.Path | None = None,
    new_project_secret: bool = False,
) -> None:
    if output.is_symlink() or (output.exists() and not overwrite):
        raise deploy.DeployError(
            f"refusing to replace {output}; use --overwrite for a regular file"
        )

    status = deploy.juju_status()
    api_url = f"http://{deploy.app_address(status, deploy.APP)}:8080"
    minio_address = deploy.app_address(status, deploy.MINIO)
    token = required_config(deploy.APP, "publish-token")
    access_key = required_config(deploy.MINIO, "access-key")
    secret_key = required_config(deploy.MINIO, "secret-key")
    ingress_url = deploy.relation_ingress_url()
    if not ingress_url and not allow_missing_ingress:
        raise deploy.DeployError(
            "Traefik has not published an ingress URL; fix ingress or pass "
            "--allow-missing-ingress and refresh later with --overwrite"
        )

    relation = deploy.relation_s3_data()
    endpoint = relation.get("endpoint") or f"http://{minio_address}:{deploy.MINIO_PORT}"
    if "://" not in endpoint:
        endpoint = f"http://{endpoint}"
    endpoint = deploy.host_reachable_endpoint(endpoint, minio_address)
    project_secret = choose_project_secret(output, secret_file, new_project_secret)

    values = {
        "API_URL": api_url,
        "API_TOKEN": token,
        "PROJECT_SECRET": project_secret,
        "ADMIN_URL": f"{api_url}/manage/",
        "INGRESS_URL": ingress_url or "",
        "S3_ENDPOINT": endpoint,
        "S3_ACCESS_KEY": relation.get("access-key") or access_key,
        "S3_SECRET_KEY": relation.get("secret-key") or secret_key,
        "S3_BUCKET": relation.get("bucket") or deploy.BUCKET,
        "S3_REGION": "us-east-1",
    }
    write_private_env(output, values, overwrite)
    print(f"Connection details written to {output} (mode 0600).")
    if not ingress_url:
        print("INGRESS_URL is empty; rerun with --overwrite after Traefik publishes it.")
    print("S3 bucket existence and host connectivity were not checked.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=pathlib.Path, default=deploy.ENV_FILE)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--allow-missing-ingress", action="store_true")
    secret = parser.add_mutually_exclusive_group()
    secret.add_argument("--project-secret-file", type=pathlib.Path)
    secret.add_argument("--new-project-secret", action="store_true")
    args = parser.parse_args(argv)
    try:
        recover(
            args.output,
            overwrite=args.overwrite,
            allow_missing_ingress=args.allow_missing_ingress,
            secret_file=args.project_secret_file,
            new_project_secret=args.new_project_secret,
        )
    except (deploy.DeployError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())