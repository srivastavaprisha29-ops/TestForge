"""Measure coverage of the bundled trusted fixture only."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from testforge.demo import ROOT, run_demo
from testforge.analysis import analyze, coverage_gaps
from testforge.boundaries import boundary_inputs
from testforge.inventory import inventory
from testforge.function_coverage import map_functions

def assess() -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for name in ("pricing.py", "test_existing.py"):
            (work / name).write_bytes((ROOT / name).read_bytes())
        env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        for args in (["coverage", "run", "--branch", "--source=pricing", "-m", "pytest", "-q", "test_existing.py"],
                     ["coverage", "json", "-o", "coverage.json"]):
            subprocess.run([sys.executable, "-m", *args], cwd=work, env=env,
                           check=True, capture_output=True, timeout=30)
        measured = json.loads((work / "coverage.json").read_text())
    static = analyze(ROOT)
    candidates = [{"file": c["file"], "line": c["line"], "inputs": boundary_inputs(c["condition"])}
                  for c in static["conditions"]]
    return {"static": static, "coverage": measured["totals"], "gaps": coverage_gaps(measured),
            "function_coverage": map_functions(inventory(ROOT), measured),
            "boundary_candidates": candidates, "defect_evidence": run_demo(),
            "scope": "trusted fixture only"}

if __name__ == "__main__":
    print(json.dumps(assess(), indent=2))
