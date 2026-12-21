"""Revision-bound coverage evidence for the bundled trusted fixture."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from testforge.inventory import inventory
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
        rows=bind(work,before,report)
        return {"scope":"trusted fixture only","source_manifest":before,"coverage_version":report["meta"]["version"],"functions":rows,"coverage":report["files"]}

if __name__=="__main__":
    first,second=measure(),measure()
    assert first==second, "Coverage measurement not reproducible"
    assert first["functions"][0]["name"]=="divide" and first["functions"][0]["missing_lines"]
    print(json.dumps(first,indent=2))
