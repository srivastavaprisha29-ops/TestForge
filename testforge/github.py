"""Bounded public GitHub snapshot ingestion; no checkout or execution."""
import base64
import hashlib
import json
import re
import tempfile
from pathlib import Path, PurePosixPath
import httpx
from urllib.parse import quote
from testforge.risk import assess_risk
from testforge.inventory import inventory
from testforge.analysis import analyze

MAX_FILES = 100
MAX_BYTES = 2_000_000
def snapshot(owner: str, repo: str, commit: str, transport=None) -> dict:
    if not all(re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,99}", x) for x in (owner,repo)):
        raise ValueError("Invalid repository")
    if not re.fullmatch(r"[A-Za-z0-9_./-]{1,100}",commit) or ".." in commit or commit.startswith("/"):
        raise ValueError("Invalid commit or branch")
    with httpx.Client(base_url="https://api.github.com", transport=transport, timeout=10, follow_redirects=False, trust_env=False) as client:
        def get(path):
            with client.stream("GET",path,headers={"Accept":"application/vnd.github+json"}) as response:
                response.raise_for_status()
                chunks = bytearray()
                for chunk in response.iter_bytes():
                    chunks.extend(chunk)
                    if len(chunks)>8_000_000:
                        raise ValueError("Response too large")
                return json.loads(chunks)
        prefix=f"/repos/{owner}/{repo}/git"
        requested_ref = commit
        if not re.fullmatch(r"[a-f0-9]{40}",commit):
            commit = get(f"/repos/{owner}/{repo}/commits/{quote(commit,safe='')}")["sha"]
            if not re.fullmatch(r"[a-f0-9]{40}",commit):
                raise ValueError("Invalid resolved commit")
        tree_sha=get(f"{prefix}/commits/{commit}")["tree"]["sha"]
        if not re.fullmatch(r"[a-f0-9]{40}",tree_sha):
            raise ValueError("Invalid tree")
        tree=get(f"{prefix}/trees/{tree_sha}?recursive=1")
        if tree.get("truncated"):
            raise ValueError("Truncated tree")
        entries=[e for e in tree["tree"] if e["type"]=="blob" and e["mode"] in ("100644","100755") and e["path"].endswith(".py")]
        if len(entries)>MAX_FILES or sum(e["size"] for e in entries)>MAX_BYTES:
            raise ValueError("Snapshot exceeds limits")
        manifest=[]
        total=0
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for e in entries:
                p=PurePosixPath(e["path"])
                if p.is_absolute() or ".." in p.parts or not p.parts or "\\" in e["path"] or not re.fullmatch(r"[a-f0-9]{40}",e["sha"]):
                    raise ValueError("Invalid tree entry")
                blob=get(f"{prefix}/blobs/{e['sha']}")
                if blob["encoding"]!="base64":
                    raise ValueError("Unsupported encoding")
                data=base64.b64decode("".join(blob["content"].split()),validate=True)
                total+=len(data)
                if total>MAX_BYTES or len(data)!=e["size"]:
                    raise ValueError("Blob size mismatch")
                git_hash=hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
                if git_hash!=e["sha"]:
                    raise ValueError("Blob hash mismatch")
                dest=root.joinpath(*p.parts)
                dest.parent.mkdir(parents=True,exist_ok=True)
                with dest.open("xb") as f: f.write(data)
                manifest.append({"file":str(p),"sha256":hashlib.sha256(data).hexdigest()})
            return {"repository":f"{owner}/{repo}","commit":commit,"requested_ref":requested_ref,"risk":assess_risk(analyze(root)),"manifest":manifest,"inventory":inventory(root),"analysis":analyze(root),"external_execution":False}
