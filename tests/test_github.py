import base64
import hashlib
import httpx
import pytest
from testforge.github import snapshot

def test_snapshot():
    data=b"def f(x): return x\n"
    sha=hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
    commit="a"*40
    tree="b"*40
    def handler(request):
        path=request.url.path
        if path.endswith("/commits/"+commit): result={"tree":{"sha":tree}}
        elif path.endswith("/trees/"+tree): result={"truncated":False,"tree":[{"type":"blob","mode":"100644","path":"a.py","size":len(data),"sha":sha}]}
        elif path.endswith("/blobs/"+sha): result={"encoding":"base64","content":base64.b64encode(data).decode()}
        else: return httpx.Response(404)
        return httpx.Response(200,json=result)
    report=snapshot("owner","repo",commit,httpx.MockTransport(handler))
    assert report["inventory"]["symbols"][0]["name"]=="f"
    assert report["commit"]==commit
    assert not report["external_execution"]

def test_invalid():
    with pytest.raises(ValueError): snapshot("owner","repo","../main")
    with pytest.raises(ValueError): snapshot("../x","repo","a"*40)

def test_truncated():
    def handler(request):
        return httpx.Response(200,json={"tree":{"sha":"b"*40}} if "/commits/" in request.url.path else {"truncated":True})
    with pytest.raises(ValueError,match="Truncated"): snapshot("owner","repo","a"*40,httpx.MockTransport(handler))


def test_ref_resolution():
    def handler(request):
        if request.url.path.endswith("/commits/main"): return httpx.Response(200,json={"sha":"a"*40})
        if request.url.path.endswith("/commits/"+"a"*40): return httpx.Response(200,json={"tree":{"sha":"b"*40}})
        return httpx.Response(200,json={"truncated":False,"tree":[]})
    result=snapshot("owner","repo","main",httpx.MockTransport(handler))
    assert result["commit"]=="a"*40 and result["requested_ref"]=="main"
