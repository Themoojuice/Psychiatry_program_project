"""Accept a tidy CSV from verified MTS tables. No imputation from national figures."""
from core import *
import sys
def parse(path):
    data=rows(path)
    keys=list(rows("data/mts_2026.csv")[0])
    for r in data:
        if not set(keys)<=r.keys() or r["year"]!="2026" or r["scope"] not in ("national","campus","state","service") or not r["source"] or not r["cohort"]:
            raise ValueError("Use data/mts_2026.csv columns and specify source, scope and cohort")
        if r["scope"]=="campus" and (not r["site_id"] or not r["respondents"].isdigit() or int(r["respondents"])<1):
            raise ValueError("Need known campus and denominator")
        for k in keys:
            if k.endswith("_pct"):
                v=r[k].strip().rstrip("%")
                if v.lower() in ("","n/a","suppressed","np","—","-","*","<10"): v=""
                if v and not 0<=float(v)<=100: raise ValueError(k)
                r[k]=v
    return data,keys
if __name__=="__main__":
    data,keys=parse(sys.argv[1] if len(sys.argv)>1 else "data/mts_2026.csv")
    for scope in ("national","campus","state","service"):
        write(LOCAL/("mts_"+scope+".csv"),[r for r in data if r["scope"]==scope],keys)
