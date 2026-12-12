from testforge.risk import assess_risk

def test_risk():
    result=assess_risk({"modules":[{"file":"a.py","imports":["b","external"]},{"file":"b.py","imports":[]}],
                        "conditions":[{"file":"b.py","line":2,"condition":"x >= 10"}]})
    assert result["edges"] == [{"source":"a.py","target":"b.py","kind":"syntactic_candidate"}]
    assert result["proposals"][0]["inputs"] == [9,10,11]
    assert result["proposals"][0]["status"] == "oracle_required"
