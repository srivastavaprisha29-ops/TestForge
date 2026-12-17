from testforge.pr_report import report
def test_static_only(tmp_path):
    (tmp_path/"sample.py").write_text("raise RuntimeError('never import')\ndef f(x):\n    return x > 10\n")
    result=report(tmp_path)
    assert result["external_execution"] is False
    assert result["verification_status"]=="not_executed"
    assert result["inventory"]["symbols"]
