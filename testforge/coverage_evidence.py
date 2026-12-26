"""Revision-bound coverage evidence for the bundled trusted fixture."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from testforge.inventory import inventory
from testforge.analysis import analyze
from testforge.risk import assess_risk
from testforge.evidence import save
from testforge.function_coverage import map_functions

ROOT=Path(__file__).resolve().parents[1]/"fixtures"/"coverage_gap"
NAMES=("calculator.py","test_existing.py")

def manifest(root):
    return {name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in NAMES}

def bind(root, expected, report):
    if manifest(root)!=expected:
        raise ValueError("Coverage source revision mismatch")
    if set(report["files"])!={"calculator.py"}:
        raise ValueError("Unexpected measured files")
    return map_functions(inventory(root),report)

def build_report(root, expected, report):
    rows = bind(root, expected, report)
    analysis = analyze(root)
    return {"schema_version": 1, "kind": "trusted_fixture_coverage",
            "scope": "trusted fixture only", "source_manifest": expected,
            "coverage_version": report["meta"]["version"], "functions": rows,
            "coverage": report["files"], "inventory": inventory(root),
            "analysis": analysis, "risk": assess_risk(analysis),
            "external_execution": False, "verification_status": "coverage_only"}

def measure():
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        for name in NAMES:
            (work/name).write_bytes((ROOT/name).read_bytes())
        before=manifest(work)
        env=dict(os.environ,PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        for args in (["coverage","run","--branch","--source=calculator","-m","pytest","-q","test_existing.py"],["coverage","json","-o","coverage.json"]):
            subprocess.run([sys.executable,"-m",*args],cwd=work,env=env,check=True,capture_output=True,timeout=30)
        report=json.loads((work/"coverage.json").read_text())
        return build_report(work, before, report)

def reproduce():
    first, second = measure(), measure()
    if first != second:
        raise RuntimeError("Coverage measurement not reproducible")
    if first["functions"][0]["name"] != "divide" or not first["functions"][0]["missing_lines"]:
        raise RuntimeError("Seeded coverage gap not detected")
    return first

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", type=Path, help="Save the reproducible report for dashboard inspection")
    args = parser.parse_args()
    evidence = reproduce()
    if args.evidence_dir is not None:
        save(evidence, args.evidence_dir)
    print(json.dumps(evidence, indent=2))
