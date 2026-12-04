"""Execute an uploaded SBOM analysis and persist its completed report."""
import json
import os
from pathlib import Path

from ..analysis import analyze
from ..config import DEFAULT_DATA, resolve_model


def load_package_health():
    configured = os.getenv("SENTINEL_HEALTH")
    path = Path(configured) if configured else Path(os.getenv("SENTINEL_DATA", str(DEFAULT_DATA))) / "package-health.json"
    if not configured and not path.is_file():
        return None
    health = json.loads(path.read_bytes())
    if not isinstance(health, dict) or any(not isinstance(record, dict) for record in health.values()):
        raise ValueError("Package health must be a JSON object with records keyed by package URL")
    return health


def analyze_upload(body, project, ranker, project_id=None):
    package_health = load_package_health()
    source = None
    if project_id and (source_map_path := os.getenv("SENTINEL_SOURCE_MAP")):
        source_map = json.loads(Path(source_map_path).read_bytes())
        if not isinstance(source_map, dict):
            raise ValueError("Source map must be a JSON object keyed by project ID")
        if (directory := source_map.get(project_id)) is not None:
            if not isinstance(directory, str) or not Path(directory).is_absolute():
                raise ValueError("The configured project source path must be absolute")
            source = Path(directory)
    return analyze(json.loads(body), Path(os.getenv("SENTINEL_DATA", str(DEFAULT_DATA))),
                   project, ranker, resolve_model()[0], package_health, source)


def save_scan(conn, project_id, report):
    scan_id = report["scan_id"]
    conn.execute("INSERT INTO scans (id, project_id, report) VALUES (?, ?, ?)",
                 (scan_id, project_id, json.dumps(report)))
    conn.executemany("INSERT INTO findings VALUES (?, ?, ?)",
                     [(finding["id"], scan_id, json.dumps(finding))
                      for finding in report["investigation_queue"]])