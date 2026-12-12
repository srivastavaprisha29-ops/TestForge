"""Trusted fixture demonstration only; never executes external repositories."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from testforge.inventory import inventory

ROOT = Path(__file__).resolve().parents[1] / "fixtures" / "boundary"

def run_demo() -> dict:
    spec = json.loads((ROOT / "spec.json").read_text())
    source = (ROOT / "pricing.py").read_bytes()
    test = f"from pricing import discount\n\ndef test_boundary():\n    assert discount({spec['threshold']}) == {spec['expected']}\n"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "pricing.py").write_bytes(source)
        (work / "test_boundary.py").write_text(test)
        result = subprocess.run([sys.executable, "-m", "pytest", "-q", "test_boundary.py"],
                                cwd=work, capture_output=True, text=True, timeout=30)
    return {"inventory": inventory(ROOT), "oracle": spec, "candidate": test,
            "source_sha256": hashlib.sha256(source).hexdigest(),
            "test_sha256": hashlib.sha256(test.encode()).hexdigest(),
            "exit_code": result.returncode, "output": result.stdout + result.stderr,
            "status": "seeded_failure_observed" if result.returncode == 1 and "assert 0 == 20" in result.stdout else "inconclusive"}

if __name__ == "__main__":
    report = run_demo()
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["status"] == "seeded_failure_observed" else 1)
