import pytest
from testforge.verification import generate_test, mutations, execute, verify_fixture

def test_invalid_oracle():
    with pytest.raises(ValueError):
        generate_test({"symbol":"x; import os","cases":[{"input":1,"expected":2}]})

def test_mutation():
    result = mutations("def f(x):\n    return x >= 10\n")
    assert len(result) == 1
    assert "x > 10" in result[0]["source"]

def test_collection_error():
    result = execute("def f(x): return x", "from target import missing\ndef test_case_0(): assert True")
    assert result["status"] == "inconclusive"

def test_verified_fixture():
    result = verify_fixture()
    assert result["status"] == "verified_fixture_difference"
    assert result["reference"]["status"] == "pass"
    assert result["defective"]["failures"] == ["test_case_1"]
    assert result["mutation_score"] == 1
    assert result["mutants"][0]["classification"] == "killed"
