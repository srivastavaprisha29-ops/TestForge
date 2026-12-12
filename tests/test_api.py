from fastapi.testclient import TestClient
from testforge.api import create_app
from testforge.evidence import save

def test_api(tmp_path):
    client = TestClient(create_app(tmp_path))
    assert client.get("/api/health").json()["external_execution"] is False
    assert client.get("/api/inventory").json()["inventory"]["symbols"]
    assert client.get("/").status_code == 200
    assert client.get("/api/evidence").json() == {"reports":[]}
    path = save({"scope":"test"},tmp_path)
    assert client.get("/api/evidence").json()["reports"] == [path.stem]
    assert client.get("/api/evidence/"+path.stem).json() == {"scope":"test"}
    path.write_text("{}")
    assert client.get("/api/evidence/"+path.stem).status_code == 409
    assert client.get("/api/evidence/invalid").status_code == 400
    assert client.get("/api/evidence/"+"a"*64).status_code == 404
