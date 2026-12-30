"""Compare a rerun to the captured behavioral baseline (not a compliance certification)."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--actual", type=Path, default=ROOT / "run-output" / "evidence-compact.json")
args = parser.parse_args()

def normalize(obj):
    # Timestamps and renderer-dependent geometry are not deterministic.
    # Preserve timestamp presence, visible status, font and colors.
    if isinstance(obj, dict):
        return {k: ("present" if k == "at" and v else normalize(v))
                for k, v in obj.items() if k != "rect"}
    if isinstance(obj, list):
        return [normalize(v) for v in obj]
    return obj

def load(path):
    doc=json.loads(path.read_text(encoding="utf-8-sig"))
    keyed={(c["site"],c["case"]):normalize(c) for c in doc["cases"]}
    if len(keyed)!=16 or len(doc["cases"])!=16:
        raise ValueError("Expected exactly 16 distinct synthetic paths")
    return keyed

expected=load(ROOT/"recorded"/"evidence-compact.json")
actual=load(args.actual)
failures=0
for case in sorted(expected.keys() | actual.keys()):
    same=expected.get(case)==actual.get(case)
    print(f"{'MATCH' if same else 'DIFF'} {case[0]}/{case[1]}")
    failures+=not same
print(f"{16-failures}/16 paths match captured consent/HTTP behavior; intentional Y defects remain.")
raise SystemExit(1 if failures else 0)
