import pytest
from testforge.proposals import validate_proposal
ORACLE={"symbol":"f","cases":[{"input":10,"expected":20}]}
def test_oracle():
    result=validate_proposal('{"inputs":[10,11,10]}',ORACLE)
    assert result["accepted"]==[{"input":10,"expected":20}]
    assert result["unresolved"]==[11]
    assert "f(10) == 20" in result["test"]
@pytest.mark.parametrize("raw",['{"inputs":[true]}','{"inputs":[10],"expected":0}','{"inputs":[]}','{"inputs":["10"]}'])
def test_reject(raw):
    with pytest.raises(ValueError): validate_proposal(raw,ORACLE)
