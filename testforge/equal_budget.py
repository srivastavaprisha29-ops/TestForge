"""Equal assertion-budget comparison on curated trusted fixtures."""
import json
import random
from testforge.benchmark import ROOT
from testforge.verification import execute, generate_test, digest

def evaluate(budget=2, seed=42):
    if type(budget) is not int or budget<1:
        raise ValueError("Positive integer budget required")
    rows=[]
    for path in sorted(ROOT.glob("*.json")):
        data=json.loads(path.read_text())
        oracle=data["oracle"]
        cases=oracle["cases"]
        if len({c["input"] for c in cases})!=len(cases) or len(cases)<budget:
            raise ValueError("Insufficient unique oracle cases")
        rng=random.Random(f"{seed}:{path.stem}")
        random_cases=rng.sample(cases,budget)
        # Generic magnitude/zero heuristic; no defective source or expected outputs used.
        ranked=sorted(cases,key=lambda c:(abs(c["input"]),c["input"]))
        selected=[ranked[0]]
        while len(selected)<budget:
            remaining=[c for c in ranked if c not in selected]
            selected.append(max(remaining,key=lambda c:min(abs(c["input"]-s["input"]) for s in selected)))
        methods={}
        for name,chosen in (("random",random_cases),("diversity",selected)):
            test=generate_test({**oracle,"cases":chosen})
            reference=execute(data["reference"],test)
            defective=execute(data["defective"],test)
            methods[name]={"inputs":[c["input"] for c in chosen],"reference":reference,"defective":defective,
                           "eligible":reference["status"]=="pass" and defective["status"] in ("pass","fail"),
                           "test":test}
        eligible=all(m["eligible"] for m in methods.values())
        rows.append({"id":path.stem,"fixture_sha256":digest(path.read_text()),"eligible":eligible,"methods":methods})
    eligible=[r for r in rows if r["eligible"]]
    return {"scope":"curated synthetic fixtures; equal assertions; not held-out; no AI comparison",
            "budget":budget,"seed":seed,"total":len(rows),"eligible":len(eligible),"rows":rows,
            "detected":{name:sum(r["methods"][name]["defective"]["status"]=="fail" for r in eligible) for name in ("random","diversity")}}

if __name__=="__main__":
    report=evaluate()
    print(json.dumps(report,indent=2))
    raise SystemExit(0 if report["total"] and report["eligible"]==report["total"] else 1)
