import pytest
from testforge.equal_budget import evaluate

def test_equal_budget():
    report=evaluate()
    assert report["total"]==report["eligible"]==3
    for row in report["rows"]:
        for method in row["methods"].values():
            assert len(set(method["inputs"]))==report["budget"]
            assert method["reference"]["status"]=="pass"
    assert all(0<=n<=3 for n in report["detected"].values())

def test_invalid_budget():
    with pytest.raises(ValueError): evaluate(0)
    with pytest.raises(ValueError): evaluate(100)
