"""Validate structured model proposals against a separately supplied oracle."""
import json
from testforge.verification import generate_test

def validate_proposal(raw: str, oracle: dict) -> dict:
    if len(raw.encode()) > 16000:
        raise ValueError("Proposal too large")
    data = json.loads(raw)
    if not isinstance(data,dict) or set(data)!={"inputs"}:
        raise ValueError("Expected inputs only")
    inputs=data["inputs"]
    if not isinstance(inputs,list) or not 1<=len(inputs)<=32 or any(type(x) is not int or abs(x)>10**9 for x in inputs):
        raise ValueError("Invalid inputs")
    known={}
    for case in oracle["cases"]:
        x,y=case["input"],case["expected"]
        if type(x) is not int or type(y) is not int or (x in known and known[x]!=y):
            raise ValueError("Invalid or conflicting oracle")
        known[x]=y
    unique=list(dict.fromkeys(inputs))
    cases=[{"input":x,"expected":known[x]} for x in unique if x in known]
    unknown=[x for x in unique if x not in known]
    return {"accepted":cases,"unresolved":unknown,"test":generate_test({**oracle,"cases":cases}) if cases else None,
            "status":"oracle_required" if unknown else "oracle_matched"}
