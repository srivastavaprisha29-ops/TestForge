"""Controlled benchmark of bundled, explicitly trusted fixtures."""
import json
import sys
from pathlib import Path
from testforge.verification import execute, generate_test, digest, mutations

ROOT = Path(__file__).resolve().parents[1] / "fixtures" / "benchmark"

def benchmark() -> dict:
    rows = []
    for fixture in sorted(ROOT.glob("*.json")):
        data = json.loads(fixture.read_text())
        oracle = data["oracle"]
        full = generate_test(oracle)
        baseline = generate_test({**oracle, "cases": [oracle["cases"][i] for i in data["baseline_indices"]]})
        ref = execute(data["reference"], full)
        baseline_ref = execute(data["reference"], baseline)
        observed = execute(data["defective"], full)
        control = execute(data["defective"], baseline)
        valid = ref["status"] == baseline_ref["status"] == "pass"
        rows.append({"id":fixture.stem,"valid":valid,"oracle":oracle,
                     "fixture_sha256":digest(fixture.read_text()),"reference":ref,
                     "baseline_reference":baseline_ref,"candidate":observed,"baseline":control,
                     "candidate_detected":valid and observed["status"]=="fail",
                     "baseline_detected":valid and control["status"]=="fail",
                     "reproduction":{"reference":data["reference"],"defective":data["defective"],
                                     "candidate_test":full,"baseline_test":baseline}})
    eligible = [r for r in rows if r["valid"] and r["candidate"]["status"]!="inconclusive" and r["baseline"]["status"]!="inconclusive"]
    return {"scope":"curated synthetic fixtures; not held-out research",
            "python":sys.version,"rows":rows,"total":len(rows),"eligible":len(eligible),
            "candidate_detected":sum(r["candidate_detected"] for r in eligible),
            "baseline_detected":sum(r["baseline_detected"] for r in eligible)}

if __name__ == "__main__":
    report = benchmark()
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["total"] and report["eligible"] == report["total"] and report["candidate_detected"] == report["total"] else 1)
