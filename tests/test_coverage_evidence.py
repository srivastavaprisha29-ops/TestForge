import pytest
from testforge.coverage_evidence import measure,bind,manifest,ROOT,NAMES

def test_measured_gap():
    first=measure()
    assert first==measure()
    rows=first["functions"]
    assert rows[0]["name"]=="divide"
    assert rows[0]["missing_lines"]==[6,7,8]
    assert rows[0]["missing_branches"]
    assert rows[1]["name"]=="add" and rows[1]["line_coverage"]==1
    assert first["kind"] == "trusted_fixture_coverage"
    assert first["verification_status"] == "coverage_only"
    assert first["external_execution"] is False
    assert first["risk"]["edges"] == [{"source": "test_existing.py", "target": "calculator.py", "kind": "syntactic_candidate"}]
    proposal=first["risk"]["proposals"][0]
    assert proposal["line"] == 6 and proposal["inputs"] == [-1, 0, 1]
    assert proposal["status"] == "oracle_required"
    assert rows[0]["score"] == 12
    assert rows[0]["reasons"] == {"missing_lines": 3, "missing_branches": 2, "changed_file": 0}

def test_revision_mismatch(tmp_path):
    for name in NAMES:
        (tmp_path/name).write_bytes((ROOT/name).read_bytes())
    expected=manifest(tmp_path)
    (tmp_path/"calculator.py").write_text("pass\n")
    with pytest.raises(ValueError,match="revision mismatch"):
        bind(tmp_path,expected,{})
