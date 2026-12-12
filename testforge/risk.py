"""Heuristic test proposals, not verified defects."""
from testforge.boundaries import boundary_inputs

def assess_risk(analysis: dict) -> dict:
    modules = analysis["modules"]
    names = {}
    for m in modules:
        path = m["file"]
        name = path.removesuffix(".py").replace("/", ".")
        if name.endswith(".__init__"):
            name = name.removesuffix(".__init__")
        names.setdefault(name, []).append(path)
    edges = []
    for m in modules:
        for imp in m["imports"]:
            if imp.startswith("."):
                continue
            matches = names.get(imp, [])
            if len(matches) == 1:
                edges.append({"source":m["file"],"target":matches[0],"kind":"syntactic_candidate"})
    proposals = []
    for c in analysis["conditions"]:
        inputs = boundary_inputs(c["condition"])
        if inputs:
            proposals.append({"file":c["file"],"line":c["line"],"condition":c["condition"],
                              "inputs":inputs,"status":"oracle_required"})
    return {"edges":edges,"proposals":proposals,"scope":"heuristic; no verified defects"}
