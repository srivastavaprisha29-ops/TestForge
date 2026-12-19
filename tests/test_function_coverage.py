from testforge.function_coverage import map_functions
from testforge.inventory import inventory

def test_mapping(tmp_path):
    (tmp_path/"a.py").write_text("def f():\n    return 1\ndef g():\n    return 2\n")
    (tmp_path/"b.py").write_text("def h():\n    return 3\n")
    report={"meta":{"branch_coverage":True},"files":{"a.py":{"executed_lines":[1,2,3],"missing_lines":[4],"missing_branches":[]}}}
    rows=map_functions(inventory(tmp_path),report,["a.py"])
    assert [r["name"] for r in rows]==["g","f","h"]
    assert rows[0]["missing_lines"]==[4]
    assert rows[0]["score"]==3
    assert rows[1]["line_coverage"]==1
    assert rows[2]["status"]=="unknown" and rows[2]["score"] is None

def test_nested(tmp_path):
    (tmp_path/"a.py").write_text("def outer():\n    def inner():\n        return 1\n    return inner\n")
    report={"meta":{"branch_coverage":True},"files":{"a.py":{"executed_lines":[1,2,4],"missing_lines":[3]}}}
    rows=map_functions(inventory(tmp_path),report)
    assert rows[0]["name"]=="inner"
    assert rows[1]["missing_lines"]==[]
