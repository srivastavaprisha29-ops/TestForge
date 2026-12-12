import pytest
from testforge.benchmark import benchmark
from testforge.evidence import save, load

def test_benchmark():
    result = benchmark()
    assert result["total"] == result["eligible"] == result["candidate_detected"] == 3
    assert result["baseline_detected"] == 0

def test_evidence(tmp_path):
    path = save({"result":1}, tmp_path)
    assert save({"result":1}, tmp_path) == path
    assert load(path) == {"result":1}
    path.write_text("{}")
    with pytest.raises(ValueError):
        load(path)
