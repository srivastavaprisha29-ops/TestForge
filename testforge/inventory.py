import ast
from pathlib import Path

def inventory(root: Path) -> dict:
    root = root.resolve()
    symbols, errors = [], []
    for path in sorted(root.rglob("*.py")):
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            continue
        if any(p.startswith(".") or p == "__pycache__" for p in path.relative_to(root).parts):
            continue
        name = path.relative_to(root).as_posix()
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeError, OSError) as exc:
            errors.append({"file": name, "error": str(exc)})
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                symbols.append({"file": name, "name": node.name, "line": node.lineno,
                                "end": node.end_lineno, "kind": type(node).__name__,
                                "test": node.name.startswith("test_") and (path.name.startswith("test_") or path.name.endswith("_test.py"))})
    return {"symbols": symbols, "errors": errors}
