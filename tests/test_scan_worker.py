import json

from fastapi.testclient import TestClient

from sbom_sentinel.api.main import app
from sbom_sentinel.workers import job_queue
from sbom_sentinel.workers.scan_worker import run_once

SAMPLE = json.dumps({
    "bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1,
    "metadata": {"component": {"type": "application", "bom-ref": "checkout-api",
                               "name": "checkout-api"}},
    "components": [
        {"type": "library", "name": "requests", "version": "2.22.0",
         "purl": "pkg:pypi/requests@2.22.0"},
        {"type": "library", "name": "urllib3", "version": "1.24.1",
         "purl": "pkg:pypi/urllib3@1.24.1"},
    ],
    "dependencies": [
        {"ref": "checkout-api", "dependsOn": ["pkg:pypi/requests@2.22.0"]},
        {"ref": "pkg:pypi/requests@2.22.0", "dependsOn": ["pkg:pypi/urllib3@1.24.1"]},
    ],
}).encode("utf-8")


def enqueue_scan(tmp_path, monkeypatch):
    monkeypatch.setenv("SENTINEL_DB", str(tmp_path / "sentinel.sqlite"))
    monkeypatch.setenv("SENTINEL_DATA", str(tmp_path))
    client = TestClient(app)
    project = client.post("/api/v1/projects", json={"name": "checkout-api"}).json()["id"]
    path = f"/api/v1/projects/{project}"
    sbom = client.post(path + "/sbom", files={"file": ("sbom.json", SAMPLE)}).json()["id"]
    queued = client.post(path + "/jobs", json={"sbom_id": sbom})
    assert queued.status_code == 202 and queued.json()["status"] == "queued"
    return client, path, queued.json()["id"]


def test_background_scan_is_visible_and_persisted(tmp_path, monkeypatch):
    client, project, job_id = enqueue_scan(tmp_path, monkeypatch)
    assert run_once()
    assert not run_once()
    job = client.get(f"/api/v1/jobs/{job_id}").json()
    assert job["status"] == "completed" and job["attempts"] == 1
    report = client.get(f'/api/v1/scans/{job["scan_id"]}').json()
    assert report["summary"]["total_components"] == 2
    assert len(client.get(project + "/scans").json()) == 1


def test_expired_owner_cannot_overwrite_reclaimed_job(tmp_path, monkeypatch):
    client, _, job_id = enqueue_scan(tmp_path, monkeypatch)
    monkeypatch.setattr(job_queue, "time", lambda: 1)
    stale = job_queue.claim()
    assert job_queue.claim() is None
    monkeypatch.setattr(job_queue, "time", lambda: 1 + job_queue.LEASE_SECONDS)
    current = job_queue.claim()
    assert not job_queue.finish(stale, error="stale failure")
    assert job_queue.finish(current, error="current failure")
    job = client.get(f"/api/v1/jobs/{job_id}").json()
    assert job["status"] == "failed" and job["attempts"] == 2 and job["error"] == "current failure"


def test_live_claim_can_extend_its_deadline(tmp_path, monkeypatch):
    client, _, job_id = enqueue_scan(tmp_path, monkeypatch)
    lease = job_queue.LEASE_SECONDS
    monkeypatch.setattr(job_queue, "time", lambda: 1)
    owner = job_queue.claim()
    monkeypatch.setattr(job_queue, "time", lambda: lease // 2)
    assert job_queue.renew(owner)
    monkeypatch.setattr(job_queue, "time", lambda: lease + 1)
    assert job_queue.claim() is None
    assert job_queue.finish(owner, error="test completion")
    assert client.get(f"/api/v1/jobs/{job_id}").json()["attempts"] == 1