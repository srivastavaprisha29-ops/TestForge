from testforge.demo import ROOT, run_demo
from testforge.inventory import inventory

def test_inventory():
    data = inventory(ROOT)
    assert not data["errors"]
    assert {s["name"] for s in data["symbols"]} == {"discount", "test_small_order", "test_large_order"}

def test_demo():
    result = run_demo()
    assert result["status"] == "seeded_failure_observed"
    assert result["exit_code"] == 1
    assert len(result["source_sha256"]) == 64

def test_malformed_source(tmp_path):
    (tmp_path / "bad.py").write_text("def broken(")
    assert inventory(tmp_path)["errors"]
