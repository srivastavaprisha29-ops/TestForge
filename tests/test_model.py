import json
import httpx
from testforge.model import propose
ORACLE={"symbol":"f","cases":[{"input":10,"expected":987654}]}

def test_default(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY",raising=False)
    assert propose(ORACLE,"threshold")["provider"]=="deterministic"
    assert propose(ORACLE,"threshold",use_model=True)["fallback_reason"]=="missing_api_key"

def test_model(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY","test-only")
    def handler(request):
        assert request.url.host=="api.openai.com"
        assert "987654" not in request.content.decode()
        return httpx.Response(200,json={"choices":[{"message":{"content":json.dumps({"inputs":[10,11]})}}]})
    result=propose(ORACLE,"threshold",use_model=True,transport=httpx.MockTransport(handler))
    assert result["provider"]=="openai"
    assert result["accepted"]==[{"input":10,"expected":987654}]
    assert result["unresolved"]==[11]

def test_invalid_model(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY","test-only")
    transport=httpx.MockTransport(lambda r:httpx.Response(200,json={"choices":[{"message":{"content":"not JSON"}}]}))
    result=propose(ORACLE,"threshold",use_model=True,transport=transport)
    assert result["provider"]=="deterministic"
    assert result["fallback_reason"]=="provider_or_validation_failure"
