"""Shared local paths and conservative scoring. Python 3.10+."""
import csv, json, math
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "local"
LOCAL.mkdir(exist_ok=True)

def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))

def rows(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write(path, data, keys=None):
    data = list(data)
    with (ROOT / path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys or list(data[0]))
        w.writeheader()
        w.writerows(data)

def dossiers():
    return [read(p) for p in sorted((ROOT/"dossiers").glob("*.yaml"))]

def decide(d, cfg):
    # Evidence strings denote distinct, manually adjudicated source families.
    # Examples: workforce-roster, independent-registrar. Never enter two reposts.
    def adequate(v):
        return len({s.strip().casefold() for s in v.get("evidence",[]) if isinstance(s,str) and s.strip()}) >= max(2,cfg["minimum_sources"])
    gates = [d["gates"][k] for k in cfg["gates"]]
    if any(g["result"]=="fail" and adequate(g) for g in gates):
        return "EXCLUDE", None
    if any(g["result"]!="pass" or not adequate(g) for g in gates):
        return "HOLD", None
    w = cfg["weights"]
    if any(not math.isfinite(x) or x<0 for x in w.values()) or sum(w.values())<=0:
        raise ValueError("Invalid weights")
    ds = [d["domains"][k] for k in w]
    scores = [i["score"] for i in ds]
    if not all(adequate(i) for i in ds) or any(type(x) not in (int,float) or not 0<=x<=100 for x in scores):
        return "NEEDS DATA", None
    avg = sum(x*y for x,y in zip(scores,w.values()))/sum(w.values())
    return "SCORED", round(max(0,avg-(cfg["penalty_once"] if min(scores)<cfg["penalty_below"] else 0)),2)
