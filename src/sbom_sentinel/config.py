"""Default local storage paths shared by the CLI and API."""
import os
from pathlib import Path

DEFAULT_DATA = Path("data/cache")
DEFAULT_MODEL = Path("artifacts/models/ranker.json")
DEMO_MODEL = Path("artifacts/models/demo-ranker.json")
DEMO_EVALUATION = Path("artifacts/metrics/demo-evaluation.json")


def resolve_model():
    if configured := os.getenv("SENTINEL_MODEL"):
        return Path(configured), False
    if DEFAULT_MODEL.is_file() or not DEMO_MODEL.is_file():
        return DEFAULT_MODEL, False
    return DEMO_MODEL, True
