"""Read-only PR assessment of the checked-out source; never imports target modules."""
import json
import argparse
from pathlib import Path
from testforge.inventory import inventory
from testforge.analysis import analyze
from testforge.risk import assess_risk

def report(root: Path):
    inv=inventory(root)
    analysis=analyze(root)
    return {"scope":"static PR assessment","external_execution":False,
            "inventory":inv,"analysis":analysis,"risk":assess_risk(analysis),
            "verification_status":"not_executed"}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    args=parser.parse_args()
    print(json.dumps(report(args.root),indent=2))
