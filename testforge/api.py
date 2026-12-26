"""Local-only API. No arbitrary repository execution."""
import re
import httpx
from pydantic import BaseModel, Field
from testforge.github import snapshot
from testforge.assessment import assess

class GitHubRequest(BaseModel):
    owner: str = Field(max_length=100)
    repo: str = Field(max_length=100)
    commit: str = Field(max_length=100)
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from testforge.analysis import analyze
from testforge.inventory import inventory
from testforge.risk import assess_risk
from testforge.evidence import load

ROOT = Path(__file__).resolve().parents[1]
def create_app(evidence_dir: Path | None = None) -> FastAPI:
    directory = evidence_dir if evidence_dir is not None else ROOT / "evidence"
    app = FastAPI(title="TestForge", version="0.1.0")
    @app.get("/api/health")
    def health():
        return {"status":"ok","scope":"local trusted fixtures","external_execution":False}
    @app.get("/api/inventory")
    def inspect_fixture():
        root = ROOT / "fixtures" / "boundary"
        analysis = analyze(root)
        return {"inventory":inventory(root),"analysis":analysis,"risk":assess_risk(analysis)}
    @app.post("/api/github")
    def github(request: GitHubRequest):
        try:
            return assess(request.owner, request.repo, request.commit, directory, fetch=snapshot)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        except (httpx.HTTPError, KeyError, TypeError, OSError) as exc:
            raise HTTPException(502, "GitHub snapshot unavailable") from exc
    @app.get("/api/evidence")
    def evidence_list():
        return {"reports":[p.stem for p in sorted(directory.glob("*.json")) if re.fullmatch(r"[a-f0-9]{64}",p.stem) and not p.is_symlink()]}
    @app.get("/api/evidence/{sha}")
    def evidence_get(sha: str):
        if not re.fullmatch(r"[a-f0-9]{64}",sha):
            raise HTTPException(400,"Invalid evidence ID")
        path = directory / (sha + ".json")
        if path.is_symlink() or not path.is_file():
            raise HTTPException(404,"Evidence not found")
        try:
            return load(path)
        except (ValueError,OSError):
            raise HTTPException(409,"Evidence integrity check failed")
    @app.get("/",response_class=HTMLResponse)
    def dashboard():
        return (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    return app

app = create_app()
