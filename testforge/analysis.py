"""Static analysis only: never imports target modules."""
import ast
from pathlib import Path

def analyze(root: Path) -> dict:
    root = root.resolve()
    modules, branches, errors = [], [], []
    for path in sorted(root.rglob("*.py")):
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            continue
        rel = path.relative_to(root)
        if any(p.startswith(".") or p == "__pycache__" for p in rel.parts):
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, SyntaxError) as exc:
            errors.append({"file": str(rel), "error": str(exc)})
            continue
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                imports.append("." * node.level + (node.module or ""))
            elif isinstance(node, (ast.If, ast.IfExp, ast.While)):
                branches.append({"file": rel.as_posix(), "line": node.lineno,
                                 "condition": ast.unparse(node.test)})
        modules.append({"file": rel.as_posix(), "imports": sorted(set(imports))})
    return {"modules": modules, "conditions": branches, "errors": errors}

def coverage_gaps(report: dict) -> list:
    """Consume coverage.py JSON; absence of coverage is not proof of a defect."""
    if not report.get("meta", {}).get("branch_coverage"):
        raise ValueError("Branch coverage required")
    gaps = []
    for file, data in sorted(report["files"].items()):
        for line in data.get("missing_lines", []):
            gaps.append({"file": file, "line": line, "kind": "uncovered_line"})
        for start, end in data.get("missing_branches", []):
            gaps.append({"file": file, "line": start, "destination": end,
                         "kind": "uncovered_branch"})
    return gaps
