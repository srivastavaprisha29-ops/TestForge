"""Map measured coverage to AST function spans; unknown is not zero."""
def map_functions(inventory: dict, report: dict, changed_files=()):
    if not report.get("meta",{}).get("branch_coverage"):
        raise ValueError("Branch coverage required")
    functions=[s for s in inventory["symbols"] if s["kind"] in ("FunctionDef","AsyncFunctionDef") and not s["test"]]
    rows=[]
    for s in functions:
        data=report["files"].get(s["file"])
        row={**s,"changed":s["file"] in changed_files,"status":"unknown","score":None,"reasons":[]}
        if data is not None:
            def owns(line):
                return s["line"]<=line<=s["end"] and not any(t["file"]==s["file"] and s["line"]<t["line"]<=line<=t["end"]<=s["end"] for t in functions)
            executed={x for x in data["executed_lines"] if owns(x)}
            missing={x for x in data["missing_lines"] if owns(x)}
            branches=[b for b in data.get("missing_branches",[]) if owns(b[0])]
            total=len(executed|missing)
            if total:
                reasons={"missing_lines":len(missing),"missing_branches":len(branches),"changed_file":int(row["changed"])}
                row.update(status="measured",executed_lines=sorted(executed),missing_lines=sorted(missing),missing_branches=branches,line_coverage=len(executed)/total,score=2*len(missing)+3*len(branches)+int(row["changed"]),reasons=reasons)
        rows.append(row)
    return sorted(rows,key=lambda r:(r["score"] is None,-(r["score"] or 0),r["file"],r["line"]))
