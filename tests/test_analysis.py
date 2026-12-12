import pytest
from testforge.analysis import analyze, coverage_gaps
from testforge.boundaries import boundary_inputs
from testforge.demo import ROOT
from testforge.coverage_demo import assess

def test_static():
    result = analyze(ROOT)
    assert not result["errors"]
    assert any(c["condition"] == "quantity > 10" for c in result["conditions"])
    assert any("pricing" in m["imports"] for m in result["modules"])

@pytest.mark.parametrize("expr,expected", [("x > 10",[9,10,11]),("x <= -2",[-3,-2,-1]),("x > y",[]),("x == True",[])])
def test_boundaries(expr, expected):
    assert boundary_inputs(expr) == expected

def test_gaps():
    assert coverage_gaps({"meta":{"branch_coverage":True},"files":{"a.py":{"missing_lines":[2],"missing_branches":[[3,5]]}}}) == [
        {"file":"a.py","line":2,"kind":"uncovered_line"},
        {"file":"a.py","line":3,"destination":5,"kind":"uncovered_branch"}]
    with pytest.raises(ValueError):
        coverage_gaps({"meta":{},"files":{}})

def test_assessment():
    result = assess()
    assert result["coverage"]["percent_covered"] == 100
    assert result["gaps"] == []
    assert any(10 in c["inputs"] for c in result["boundary_candidates"])
    assert result["defect_evidence"]["status"] == "seeded_failure_observed"
