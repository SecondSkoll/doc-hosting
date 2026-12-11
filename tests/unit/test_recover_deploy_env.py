"""Recovery reads existing deployment state without changing Juju."""

from __future__ import annotations

import stat

import pytest

from scripts import deploy, recover_deploy_env as recovery


@pytest.fixture
def live_state(monkeypatch):
    monkeypatch.setattr(deploy, "juju_status", lambda: {"applications": {}})
    monkeypatch.setattr(
        deploy, "app_address", lambda status, app: f"{app}.cluster.local"
    )
    configs = {
        (deploy.APP, "publish-token"): "live-token",
        (deploy.MINIO, "access-key"): "live-access-key",
        (deploy.MINIO, "secret-key"): "live-secret-key",
    }
    monkeypatch.setattr(
        recovery, "required_config", lambda app, name: configs[(app, name)]
    )
    monkeypatch.setattr(
        deploy, "relation_ingress_url", lambda: "http://ingress.example/docs"
    )
    monkeypatch.setattr(
        deploy,
        "relation_s3_data",
        lambda: {
            "bucket": "docs-bucket",
            "endpoint": "http://minio.doc-hosting.svc.cluster.local:9000",
        },
    )


def test_recovers_all_values_and_private_permissions(tmp_path, live_state):
    output = tmp_path / ".juju-deploy.env"
    recovery.recover(output, new_project_secret=True)

    assert stat.S_IMODE(output.stat().st_mode) == 0o600
    values = dict(line.split("=", 1) for line in output.read_text().splitlines())
    assert list(values) == [
        "API_URL", "API_TOKEN", "PROJECT_SECRET", "ADMIN_URL", "INGRESS_URL",
        "S3_ENDPOINT", "S3_ACCESS_KEY", "S3_SECRET_KEY", "S3_BUCKET", "S3_REGION",
    ]
    assert values["API_URL"] == "http://doc-hosting-api.cluster.local:8080"
    assert values["API_TOKEN"] == "live-token"
    assert values["PROJECT_SECRET"]
    assert values["ADMIN_URL"] == values["API_URL"] + "/manage/"
    assert values["INGRESS_URL"] == "http://ingress.example/docs"
    assert values["S3_ENDPOINT"] == "http://minio.cluster.local:9000"
    assert values["S3_ACCESS_KEY"] == "live-access-key"
    assert values["S3_SECRET_KEY"] == "live-secret-key"
    assert values["S3_BUCKET"] == "docs-bucket"
    assert values["S3_REGION"] == "us-east-1"

    with pytest.raises(deploy.DeployError, match="refusing to replace"):
        recovery.recover(output)
    recovery.recover(output, overwrite=True)
    assert dict(line.split("=", 1) for line in output.read_text().splitlines())[
        "PROJECT_SECRET"
    ] == values["PROJECT_SECRET"]


def test_requires_secret_when_file_missing(tmp_path, live_state):
    output = tmp_path / ".juju-deploy.env"
    with pytest.raises(deploy.DeployError, match="cannot be read from Juju"):
        recovery.recover(output)
    assert not output.exists()


def test_reads_live_config_without_generating_or_setting_credentials(monkeypatch):
    commands = []

    def read_json(command):
        commands.append(command)
        return {"settings": {"publish-token": {"value": "configured-token"}}}

    monkeypatch.setattr(deploy, "run_json", read_json)
    assert recovery.required_config(deploy.APP, "publish-token") == "configured-token"
    assert commands == [
        ["juju", "config", deploy.APP, "--format=json", "-m", deploy.MODEL]
    ]


def test_restores_project_secret_from_file(tmp_path, live_state):
    output = tmp_path / ".juju-deploy.env"
    backup = tmp_path / "saved-secret"
    backup.write_text("original-secret\n")
    recovery.recover(output, secret_file=backup)
    assert "PROJECT_SECRET=original-secret\n" in output.read_text()


def test_pending_ingress_requires_explicit_opt_in(tmp_path, live_state, monkeypatch):
    monkeypatch.setattr(deploy, "relation_ingress_url", lambda: None)
    output = tmp_path / ".juju-deploy.env"
    with pytest.raises(deploy.DeployError, match="has not published"):
        recovery.recover(output, new_project_secret=True)
    assert not output.exists()
    recovery.recover(output, new_project_secret=True, allow_missing_ingress=True)
    assert "INGRESS_URL=\n" in output.read_text()


def test_existing_file_is_untouched_on_error(tmp_path, live_state):
    output = tmp_path / ".juju-deploy.env"
    output.write_text("PROJECT_SECRET=saved-secret\nAPI_TOKEN=old-token\n")
    original = output.read_text()
    with pytest.raises(deploy.DeployError, match="refusing to replace"):
        recovery.recover(output)
    assert output.read_text() == original


def test_rejects_symlink_and_conflicting_backup(tmp_path, live_state):
    original = tmp_path / "original"
    original.write_text("PROJECT_SECRET=original-secret\n")
    link = tmp_path / ".juju-deploy.env"
    link.symlink_to(original)
    with pytest.raises(deploy.DeployError, match="refusing to replace"):
        recovery.recover(link, overwrite=True)
    link.unlink()
    link.write_text("PROJECT_SECRET=original-secret\n")
    backup = tmp_path / "backup"
    backup.write_text("different-secret\n")
    with pytest.raises(deploy.DeployError, match="differs"):
        recovery.recover(link, overwrite=True, secret_file=backup)
    assert link.read_text() == "PROJECT_SECRET=original-secret\n"