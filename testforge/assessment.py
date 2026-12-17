"""Persist a reproducible static assessment without executing target code."""
from pathlib import Path
from testforge.github import snapshot
from testforge.evidence import save

def assess(owner: str, repo: str, ref: str, directory: Path, *, fetch=snapshot):
    result=fetch(owner,repo,ref)
    report={**result,"schema_version":1,"scope":"public repository static assessment",
            "external_execution":False,"verification_status":"not_executed",
            "summary":{"files":len(result["manifest"]),"symbols":len(result["inventory"]["symbols"]),
                       "parse_errors":len(result["inventory"]["errors"]),
                       "dependency_candidates":len(result["risk"]["edges"]),
                       "test_proposals":len(result["risk"]["proposals"])}}
    path=save(report,directory)
    return {**report,"evidence_id":path.stem}
