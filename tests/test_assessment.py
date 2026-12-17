from fastapi.testclient import TestClient
from testforge.api import create_app
from testforge.assessment import assess
from testforge.evidence import load

def fake(owner,repo,ref):
    return {"repository":owner+"/"+repo,"commit":"a"*40,"requested_ref":ref,
            "manifest":[{"file":"a.py","sha256":"b"*64}],
            "inventory":{"symbols":[{"name":"f"}],"errors":[]},
            "analysis":{"modules":[],"conditions":[]},
            "risk":{"edges":[],"proposals":[{"status":"oracle_required"}]}}

def test_persistence(tmp_path):
    first=assess("owner","repo","main",tmp_path,fetch=fake)
    second=assess("owner","repo","main",tmp_path,fetch=fake)
    assert first==second
    assert first["summary"]["test_proposals"]==1
    assert first["verification_status"]=="not_executed"
    stored=load(tmp_path/(first["evidence_id"]+".json"))
    assert stored=={k:v for k,v in first.items() if k!="evidence_id"}

def test_api_workflow(tmp_path,monkeypatch):
    import testforge.api as api
    monkeypatch.setattr(api,"snapshot",fake)
    client=TestClient(create_app(tmp_path))
    response=client.post("/api/github",json={"owner":"owner","repo":"repo","commit":"main"})
    assert response.status_code==200
    result=response.json()
    key=result["evidence_id"]
    assert client.get("/api/evidence").json()["reports"]==[key]
    assert client.get("/api/evidence/"+key).json()["commit"]=="a"*40
    assert result["external_execution"] is False
