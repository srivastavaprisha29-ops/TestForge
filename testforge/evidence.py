"""Persist and validate content-addressed JSON evidence."""
import hashlib
import json
from pathlib import Path

def canonical(report: dict) -> bytes:
    return json.dumps(report, sort_keys=True, separators=(",",":"), allow_nan=False).encode()

def save(report: dict, directory: Path) -> Path:
    data = canonical(report)
    sha = hashlib.sha256(data).hexdigest()
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (sha + ".json")
    try:
        with path.open("xb") as f:
            f.write(data)
    except FileExistsError:
        if path.read_bytes() != data:
            raise ValueError("Existing evidence differs")
    return path

def load(path: Path) -> dict:
    data = path.read_bytes()
    if path.name != hashlib.sha256(data).hexdigest() + ".json":
        raise ValueError("Evidence hash mismatch")
    report = json.loads(data)
    if not isinstance(report, dict):
        raise ValueError("Expected evidence object")
    return report
