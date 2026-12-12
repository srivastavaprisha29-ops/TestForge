"""Differential and mutation verification for bundled trusted fixtures only."""
import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "fixtures" / "verification"

def digest(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()

def generate_test(spec: dict) -> str:
    symbol = spec["symbol"]
    if not symbol.isidentifier() or symbol.startswith("_"):
        raise ValueError("Invalid symbol")
    cases = spec["cases"]
    if not cases or any(type(c["input"]) is not int or type(c["expected"]) is not int for c in cases):
        raise ValueError("Integer oracle cases required")
    return "from target import " + symbol + "\n\n" + "\n".join(
        f"def test_case_{i}():\n    assert {symbol}({c['input']}) == {c['expected']}\n"
        for i,c in enumerate(cases))

def mutations(source: str) -> list[dict]:
    result = []
    replacements = {ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Lt: ast.LtE,
                    ast.LtE: ast.Lt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}
    tree = ast.parse(source)
    for index, node in enumerate(ast.walk(tree)):
        if not isinstance(node, ast.Compare):
            continue
        for op_index, op in enumerate(node.ops):
            if type(op) not in replacements:
                continue
            copy = ast.parse(source)
            target = list(ast.walk(copy))[index]
            target.ops[op_index] = replacements[type(op)]()
            result.append({"id": f"{index}:{op_index}", "line": node.lineno,
                           "operator": type(op).__name__, "source": ast.unparse(copy)})
    return result

def execute(source: str, test: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "target.py").write_text(source)
        (work / "test_oracle.py").write_text(test)
        env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        try:
            run = subprocess.run([sys.executable, "-m", "pytest", "-q", "--junitxml=result.xml", "test_oracle.py"],
                                 cwd=work, env=env, capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired:
            return {"status":"inconclusive", "reason":"timeout", "source_sha256":digest(source), "test_sha256":digest(test)}
        import xml.etree.ElementTree as ET
        try:
            cases = ET.parse(work / "result.xml").findall(".//testcase")
            failures = [c.get("name") for c in cases if c.find("failure") is not None]
            errors = [c.get("name") for c in cases if c.find("error") is not None]
            skipped = [c.get("name") for c in cases if c.find("skipped") is not None]
            expected_count = sum(isinstance(n, ast.FunctionDef) and n.name.startswith("test_") for n in ast.parse(test).body)
            valid = len(cases) == expected_count and not errors and not skipped and expected_count > 0
        except (OSError, ET.ParseError):
            failures, valid = [], False
        status = "pass" if valid and run.returncode == 0 and not failures else "fail" if valid and run.returncode == 1 and failures else "inconclusive"
        return {"status":status, "failures":failures, "exit_code":run.returncode,
                "output":run.stdout + run.stderr, "source_sha256":digest(source), "test_sha256":digest(test)}

def verify_fixture() -> dict:
    spec = json.loads((ROOT / "spec.json").read_text())
    test = generate_test(spec)
    reference = (ROOT / "reference.py").read_text()
    defective = (ROOT / "defective.py").read_text()
    baseline = execute(reference, test)
    observed = execute(defective, test)
    mutants = []
    if baseline["status"] == "pass":
        for mutant in mutations(reference):
            result = execute(mutant["source"], test)
            mutants.append({"id":mutant["id"], "line":mutant["line"], "operator":mutant["operator"],
                            "result":result, "classification":{"pass":"survived","fail":"killed"}.get(result["status"],"inconclusive")})
    killed = sum(m["classification"] == "killed" for m in mutants)
    valid = sum(m["classification"] != "inconclusive" for m in mutants)
    return {"scope":"trusted fixture only", "oracle":spec, "oracle_sha256":digest(json.dumps(spec,sort_keys=True)),
            "test":test, "reference":baseline, "defective":observed, "mutants":mutants,
            "mutation_score":killed/valid if valid else None,
            "status":"verified_fixture_difference" if baseline["status"]=="pass" and observed["status"]=="fail" else "inconclusive"}

if __name__ == "__main__":
    report = verify_fixture()
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["status"] == "verified_fixture_difference" else 1)
